import sys
import os
from .glm2.quantization import W8A16Linear
from torch import nn
import torch
import math
from typing import Tuple, List
from transformers import AutoModel
from transformers import AutoTokenizer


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


def load_checkpoint(checkpoint_path, model, optim=None, sched=None):
    assert os.path.isfile(checkpoint_path)
    checkpoint = torch.load(checkpoint_path, map_location=torch.device(0))
    print(f"Model of epoch {checkpoint['epoch']} is loaded")

    model.load_state_dict(checkpoint['model'], strict=False)
    if optim is not None and sched is not None:
        optim.load_state_dict(checkpoint['optimizer'])
        sched.load_state_dict(checkpoint['scheduler'])
        return model, optim, sched, checkpoint['epoch']
    else:
        return model, checkpoint['epoch']


def predict(checkpoint_path, return_data, history, max_length):
    os.chdir('/root/my_test/savefile/core/work_need_dir')
    model = AutoModel.from_pretrained('work_need_dir/THUDM/chatglm2-6b-int4', trust_remote_code=True).cuda(1)
    qlinear_conversion(model)

    # 可以自行决定是否要把最后一层变成float32，注意此处要和训练一致
    # class CastOutputToFloat(nn.Sequential):
    #     def forward(self, x): return super().forward(x).to(torch.float32)
    # model.transformer.output_layer = CastOutputToFloat(model.transformer.output_layer)
    add_lora_layers(model)
    freeze_model(model)

    # 修改checkpoint_path
    # checkpoint_path = checkpoint_path
    model, epoch = load_checkpoint(checkpoint_path, model)
    tokenizer = AutoTokenizer.from_pretrained('work_need_dir/THUDM/chatglm2-6b-int4', trust_remote_code=True)
    # max_seq_len = 512
    # history = []
    # 调整参数，temperature过低会造成较多重复
    top_p, temperature = 0.8, 1.0
    model.eval()
    original_max_length = 48
    prompt_history = ('你现在是一个微信聊天机器人，接下来你要根据我的提问，作出相应的回答。',
                      '好的，请开始你的提问。')
    sen = return_data
    if len(history) % 4 == 0:
        history = [prompt_history]
        max_length = original_max_length
    # 限制每条回答的长度
    max_length += len(sen) + 20
    with torch.autocast('cuda'):
        response, history = model.chat(tokenizer, sen, max_length=max_length,
                                       top_p=top_p, temperature=temperature, history=history)
    # 因为原数据集中每段语料最多包含三轮对话，因此上下文只考虑四轮对话（包括prompt）
    # 可根据数据集自行修改
    return response, history,max_length
