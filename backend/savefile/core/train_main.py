import torch
print(torch.version.cuda)
import os
from savefile.core.glm2.quantization import W8A16Linear
from torch import nn
import math
from typing import Tuple, List
from transformers import AutoModel
from torch.nn.utils.rnn import pad_sequence
from transformers import get_cosine_schedule_with_warmup
from datasets import Dataset
from transformers import AutoTokenizer
from torch.utils.data import DataLoader
from tqdm.notebook import tqdm
from collections import OrderedDict


def cal_acc(logits, labels):
    with torch.no_grad():
        non_pad_mask = labels.ne(-100)
        n_correct = logits.argmax(dim=-1).eq(labels).masked_select(non_pad_mask).sum().item()
        n_total = non_pad_mask.sum().item()
    return n_correct, n_total


def train_epoch(model, epoch, train_dl, optim, scheduler, iters, accum_steps=2,
                saving_iters=200, saving_path=None, logging_iters=50):
    assert saving_path is not None

    train_loss = []
    epoch_correct_num, epoch_total_num = 0, 0
    model.train()

    epoch_iter = len(train_dl)
    ptdl = tqdm(train_dl)
    grad_norm = 0.0
    lr = optim.param_groups[0]['lr']

    for batch_idx, batch in enumerate(ptdl):
        labels = batch['labels']
        with torch.autocast('cuda'):
            outputs = model(**batch)
            loss, logits = outputs.loss, outputs.logits

        loss = loss / accum_steps
        loss.backward()

        train_loss.append(outputs.loss.item())
        n_correct, n_total = cal_acc(logits, labels)

        if ((batch_idx + 1) % accum_steps == 0) or (batch_idx + 1 == epoch_iter):
            grad_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optim.step()
            optim.zero_grad()
            scheduler.step()
            lr = optim.param_groups[0]['lr']

        if (iters + 1) % saving_iters == 0:
            save_checkpoint(saving_path, model, optim, scheduler, epoch, iters)

        if (iters + 1) % logging_iters == 0:
            print(f'Epoch {epoch}: Train_loss = {sum(train_loss) / len(train_loss): .3f}, ' \
                  f'train_acc = {epoch_correct_num / epoch_total_num: .3f}, grad = {grad_norm: .3f}, lr = {lr: .4e}')
        iters += 1
        ptdl.set_description(
            f'Epoch {epoch}: Train_loss = {train_loss[-1]: .3f}, ' \
            f'train_acc = {n_correct / n_total: .3f}, grad = {grad_norm: .3f}, lr = {lr: .4e}')

        epoch_correct_num += n_correct
        epoch_total_num += n_total

    epoch_loss = sum(train_loss) / len(train_loss)
    epoch_acc = epoch_correct_num / epoch_total_num
    print(f'Epoch {epoch}: Train_epoch_loss = {epoch_loss: .3f}, ' \
          f'train_epoch_acc = {epoch_acc: .3f}')
    return iters, epoch_loss, epoch_acc


def val_epoch(model, epoch, val_dl):
    val_loss = []
    epoch_correct_num, epoch_total_num = 0, 0
    model.eval()
    with torch.no_grad():
        pvdl = tqdm(val_dl)
        for batch in pvdl:
            labels = batch['labels']
            with torch.autocast('cuda'):
                outputs = model(**batch)
                loss, logits = outputs.loss, outputs.logits
            val_loss.append(loss.item())
            n_correct, n_total = cal_acc(logits, labels)

            pvdl.set_description(
                f'Epoch {epoch}: Validation_loss = {val_loss[-1]: .3f}, ' \
                f'Validation_acc = {n_correct / n_total: .3f}')

            epoch_correct_num += n_correct
            epoch_total_num += n_total

    epoch_loss = sum(val_loss) / len(val_loss)
    epoch_acc = epoch_correct_num / epoch_total_num
    print(f'Epoch {epoch}: Val_epoch_loss = {epoch_loss: .3f}, ' \
          f'val_epoch_acc = {epoch_acc: .3f}')

    return epoch_loss, epoch_acc


def save_checkpoint(path, model, optim, sched, epoch, iters):
    lr = optim.param_groups[0]['lr']
    model_state = OrderedDict((name, param) for name, param in model.named_parameters() \
                              if param.requires_grad)

    checkpoint_path = os.path.join(path, f'checkpoint{iters + 1}.pth')
    print(f"Model of epoch {epoch} saved at checkpoint{iters + 1}.pth, lr={lr:.4}")

    old_checkpoint = os.path.join(path, f'checkpoint{iters + 1 - 400}.pth')

    if os.path.exists(old_checkpoint):
        os.remove(old_checkpoint)

    torch.save({
        'model': model_state,
        'optimizer': optim.state_dict(),
        'scheduler': sched.state_dict(),
        'epoch': epoch
    }, checkpoint_path)


def load_checkpoint(checkpoint_path, model, optim=None, sched=None):
    checkpoint = torch.load(checkpoint_path, map_location=torch.device(0))
    print(f"Model of epoch {checkpoint['epoch']} is loaded")

    model.load_state_dict(checkpoint['model'], strict=False)
    if optim is not None and sched is not None:
        optim.load_state_dict(checkpoint['optimizer'])
        sched.load_state_dict(checkpoint['scheduler'])
        return model, optim, sched, checkpoint['epoch']
    else:
        return model, checkpoint['epoch']


def modify_module(module):
    shape = module.weight.shape

    bias_tensor = torch.empty_like(module.bias) if module.bias is not None else None

    temp_qlinear = QuantizedLinear(4, weight_tensor=None,
                                   bias_tensor=bias_tensor,
                                   in_features=shape[1],
                                   out_features=shape[0],
                                   device=module.weight.device,
                                   dtype=torch.half,
                                   empty_init=True)
    with torch.no_grad():
        temp_qlinear.weight.copy_(module.weight)
        if bias_tensor is not None:
            temp_qlinear.bias.copy_(module.bias)

        temp_qlinear.weight_scale.copy_(module.weight_scale)
    return temp_qlinear


def qlinear_conversion(model):
    for name, child in model.named_children():
        if 'QuantizedLinear' in str(type(child)):
            setattr(model, name, modify_module(child))
        else:
            qlinear_conversion(child)


def add_lora_layers(
        model,
        module_names: Tuple = ("query_key_value", 'output_layer'),
        r: int = 8,
        lora_alpha: float = 16,
        lora_dropout: float = 0.1,
        ignore_layers: List[int] = []
):
    module_types: Tuple = (nn.Linear, nn.Sequential)

    # disable dropout in frozen layers
    for module in model.modules():
        if isinstance(module, nn.Dropout):
            module.p = 0.0
    # replace chosen linear modules with lora modules
    for name, module in model.named_children():
        if name in module_names:
            if isinstance(module, nn.Sequential):
                module = module[0]
            temp_lora = create_qlora(module, r=r, lora_dropout=lora_dropout, lora_alpha=lora_alpha)
            setattr(model, name, temp_lora)
        else:
            ignore_layers_str = [str(i) for i in ignore_layers]
            if name not in ignore_layers_str:
                add_lora_layers(module, r=r, lora_dropout=lora_dropout,
                                lora_alpha=lora_alpha, ignore_layers=ignore_layers)


def unfreeze_model(model):
    """Unfreezes all parameters in a model by setting requires_grad to True."""
    for name, param in model.named_parameters():
        param.requires_grad = True


def freeze_model(model):
    """Freezes all layers except the LoRa modules and lm_head."""
    for name, param in model.named_parameters():
        if "lora" not in name:
            param.requires_grad = False


def create_qlora(module, r, lora_dropout, lora_alpha):
    """Converts a linear module to a LoRA linear module."""
    k, d = module.weight.shape
    bias_tensor = torch.empty_like(module.bias) if module.bias is not None else None
    quantized = 'QuantizedLinear' in str(type(module))
    if quantized:
        lora = QLinearLoRA(4, bias=bias_tensor, device=module.weight.device,
                           in_features=d, out_features=k, dtype=torch.half,
                           r=r, lora_dropout=lora_dropout, lora_alpha=lora_alpha)
    else:
        lora = LinearLoRA(in_features=d, out_features=k, bias=bias_tensor,
                          device=module.weight.device, dtype=torch.half,
                          r=r, lora_dropout=lora_dropout, lora_alpha=lora_alpha)
    with torch.no_grad():
        lora.pretrained.weight.copy_(module.weight)
        if bias_tensor is not None:
            lora.pretrained.bias.copy_(module.bias)
        if quantized:
            lora.pretrained.weight_scale.copy_(module.weight_scale)
    return lora


def print_trainable_parameters(model):
    """
    Prints the number of trainable parameters in the model.
    """
    trainable_params = 0
    all_param = 0
    for _, param in model.named_parameters():
        all_param += param.numel()
        if param.requires_grad:
            trainable_params += param.numel()
    print(
        f"trainable params: {trainable_params} || all params: {all_param} || trainable%: {100 * trainable_params / all_param}"
    )


def convert_txt(filepath: str):
    with open(filepath, 'r', encoding='utf8') as f:
        data = f.read().split('\n\n')
    data_dict = {'q': [], 'v': []}
    for sen in data:
        sen_list = sen.strip().split('\n')
        q_list = ['[Round 0]\n问：你现在是一个微信聊天机器人，接下来你要根据我的提问，作出相应的回答。\n答：']
        v_list = ['好的，请开始你的提问。\n']
        for i in range(0, len(sen_list) - 1, 2):
            q_list.append(f'[Round {i // 2 + 1}]\n问：{sen_list[i]}\n答：')
            v_list.append(f'{sen_list[i + 1]}\n')

        data_dict['q'].append(q_list)
        data_dict['v'].append(v_list)
    return data_dict


def preprocess(sample):
    seq_len_list = []
    qv_list = []
    for q, v in zip(sample['q'], sample['v']):
        tok_q = tokenizer.encode(q, max_length=max_seq_len, truncation=True)
        tok_v = tokenizer.encode(v, max_length=max_seq_len, truncation=True,
                                 add_special_tokens=False)

        qv_list.extend(tok_q + tok_v)
        seq_len_list.extend([len(tok_q), len(tok_v)])

    seq_starts = []
    cur_sum = 0
    for seq_len in seq_len_list:
        cur_sum += seq_len
        seq_starts.append(cur_sum)

    return {'input_ids': qv_list, 'seq_starts': seq_starts}


def collate_fn(batch):
    input_ids = [torch.tensor(b['input_ids'], dtype=torch.long) for b in batch]
    seq_starts = [b['seq_starts'] for b in batch]
    inputs = pad_sequence(input_ids, batch_first=True, padding_value=tokenizer.eos_token_id)
    labels = torch.ones_like(inputs) * (-100)
    for i in range(len(labels)):
        for j in range(0, len(seq_starts[i]), 2):
            labels[i, seq_starts[i][j]: seq_starts[i][j + 1]] = \
                input_ids[i][seq_starts[i][j]: seq_starts[i][j + 1]]

    return {'input_ids': inputs.cuda(1), 'labels': labels.cuda(1)}


class QuantizedLinear(nn.Linear):
    def __init__(self, weight_bit_width: int, weight_tensor=None, bias_tensor=None, empty_init=False, *args, **kwargs):
        super(QuantizedLinear, self).__init__(*args, **kwargs)
        self.weight_bit_width = weight_bit_width

        shape = self.weight.shape
        del self.weight

        if weight_tensor is None or empty_init:
            self.weight = torch.empty(
                shape[0], shape[1], dtype=torch.int8, device=kwargs["device"]
            )
            self.weight_scale = torch.empty(shape[0], dtype=kwargs["dtype"], device=kwargs["device"])
        else:
            self.weight_scale = (weight_tensor.abs().max(dim=-1).values / ((2 ** (weight_bit_width - 1)) - 1)).half()
            self.weight = torch.round(weight_tensor / self.weight_scale[:, None]).to(torch.int8)
            if weight_bit_width == 4:
                self.weight = compress_int4_weight(self.weight)

        self.weight = nn.Parameter(self.weight.to(kwargs["device"]), requires_grad=False)
        self.weight_scale = nn.Parameter(self.weight_scale.to(kwargs["device"]), requires_grad=False)
        if bias_tensor is not None:
            self.bias = nn.Parameter(bias_tensor.to(kwargs["device"]), requires_grad=False)
        else:
            self.bias = None

    def forward(self, input):
        output = W8A16Linear.apply(input, self.weight, self.weight_scale, self.weight_bit_width)
        if self.bias is not None:
            output = output + self.bias
        return output


class QLinearLoRA(nn.Module):
    def __init__(
            self,
            weight_bit_width,
            bias,
            device,
            in_features,
            out_features,
            dtype=torch.half,
            r: int = 8,
            lora_alpha: int = 16,
            lora_dropout: float = 0.,
    ):
        super().__init__()
        self.r = r
        self.lora_alpha = lora_alpha
        self.lora_dropout = nn.Dropout(lora_dropout)

        assert r > 0, "Variable 'r' is not greater than zero. Choose a rank of 1 or greater."

        #         self.pretrained = nn.Linear(in_dim, out_dim, bias=True)
        self.pretrained = QuantizedLinear(weight_bit_width, weight_tensor=None, bias_tensor=bias,
                                          device=device, in_features=in_features, out_features=out_features,
                                          dtype=dtype, empty_init=True)

        self.lora_A = nn.Linear(in_features * 2, r, bias=False, device=device)
        nn.init.kaiming_uniform_(self.lora_A.weight, a=math.sqrt(5))

        self.lora_B = nn.Linear(r, out_features, bias=False, device=device)
        nn.init.constant_(self.lora_B.weight, 0)

        # scaling constant
        self.scaling = self.lora_alpha / self.r

    def forward(self, x):
        pretrained_out = self.pretrained(x)
        lora_out = self.lora_B(self.lora_A(self.lora_dropout(x))) * self.scaling
        return pretrained_out + lora_out


class LinearLoRA(nn.Module):
    def __init__(
            self,
            in_features,
            out_features,
            bias,
            device,
            dtype=torch.half,
            r: int = 8,
            lora_alpha: int = 16,
            lora_dropout: float = 0.,
    ):
        super().__init__()
        self.r = r
        self.lora_alpha = lora_alpha
        self.lora_dropout = nn.Dropout(lora_dropout)

        assert r > 0, "Variable 'r' is not greater than zero. Choose a rank of 1 or greater."

        requires_bias = bias is not None
        #         self.pretrained = nn.Linear(in_dim, out_dim, bias=True)
        self.pretrained = nn.Linear(in_features=in_features, out_features=out_features,
                                    bias=requires_bias, dtype=dtype, device=device)
        self.pretrained.weight.requires_grad = False
        if requires_bias:
            self.pretrained.bias.requires_grad = False

        self.lora_A = nn.Linear(in_features, r, bias=False, device=device)
        nn.init.kaiming_uniform_(self.lora_A.weight, a=math.sqrt(5))

        self.lora_B = nn.Linear(r, out_features, bias=False, device=device)
        nn.init.constant_(self.lora_B.weight, 0)

        # scaling constant
        self.scaling = self.lora_alpha / self.r

    def forward(self, x):
        pretrained_out = self.pretrained(x)
        lora_out = self.lora_B(self.lora_A(self.lora_dropout(x))) * self.scaling
        return pretrained_out + lora_out


tokenizer = AutoTokenizer.from_pretrained('/root/my_test/savefile/core/work_need_dir/THUDM/chatglm2-6b-int4', trust_remote_code=True)
max_seq_len = 512


# train_txt = "train_ren.txt"
# val_txt = "val_ren.txt"
# batch_size = 4
# save_path = 'checkpoint'
# num_epochs = 30
def train_by_txt(save_path, val_txt, train_txt, batch_size=4, num_epochs=2):
    os.chdir('/root/my_test/savefile/core/work_need_dir')
    train_txt=f"/root/my_test/{train_txt}"
    val_txt=f"/root/my_test/{val_txt}"
    save_path=f"/root/my_test/{save_path}"
    if not os.path.isdir(save_path):
        os.mkdir(save_path)

    model = AutoModel.from_pretrained('work_need_dir/THUDM/chatglm2-6b-int4', trust_remote_code=True).cuda(1)

    model.gradient_checkpointing_enable()  # reduce number of stored activations
    model.enable_input_require_grads()

    # 可以自行决定是否要把最后一层变成float32
    # class CastOutputToFloat(nn.Sequential):
    #     def forward(self, x): return super().forward(x).to(torch.float32)
    # model.transformer.output_layer = CastOutputToFloat(model.transformer.output_layer)

    add_lora_layers(model)
    freeze_model(model)
    print_trainable_parameters(model)

    train_dict = convert_txt(train_txt)
    train_data = Dataset.from_dict(train_dict)
    val_dict = convert_txt(val_txt)
    val_data = Dataset.from_dict(val_dict)
    print(train_data[0])

    tokenized_train_data = train_data.map(function=preprocess)
    tokenized_val_data = val_data.map(function=preprocess)

    print(tokenizer.decode(collate_fn([tokenized_train_data[0]])['labels'][0]))

    train_dataloader = DataLoader(
        tokenized_train_data.remove_columns(['q', 'v']), shuffle=True, batch_size=batch_size, collate_fn=collate_fn
    )
    val_dataloader = DataLoader(
        tokenized_val_data.remove_columns(['q', 'v']), shuffle=True, batch_size=batch_size, collate_fn=collate_fn
    )

    num_training_steps = num_epochs * len(train_dataloader)

    optim = torch.optim.Adam(model.parameters(), lr=5e-4)
    sched = get_cosine_schedule_with_warmup(optim, 0, num_training_steps)

    cur_epochs = 0
    # 恢复训练时，load_model = True
    load_model = False

    if load_model:
        checkpoint_path = ''
        assert checkpoint_path != ''
        model, optim, sched, cur_epochs = load_checkpoint(checkpoint_path,
                                                          model, optim, sched)
        cur_epochs += 1

    iters = cur_epochs * len(train_dataloader)

    # 加载checkpoint时，决定是否更改学习率
    updated_lr = None
    if updated_lr is not None:
        optim.param_groups[0]['lr'] = updated_lr
        sched.base_lrs = [updated_lr]
        print(f'Updated lr = {updated_lr}')

    for epoch in range(cur_epochs, num_epochs):
        iters, train_epoch_loss, train_epoch_acc = \
            train_epoch(model, epoch, train_dataloader, optim, sched, iters,
                        accum_steps=2, saving_iters=200, saving_path=save_path)
        val_epoch_loss, val_epoch_acc = \
            val_epoch(model, epoch, val_dataloader)
