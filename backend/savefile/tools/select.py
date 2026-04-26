import random


def split_dataset(file_path: str, value_name: str, val_size=0.2):
    with open(file_path, 'r', encoding='utf8') as f:
        data = f.read().split('\n\n')
    random.shuffle(data)
    val_idx = int(val_size * len(data))
    train_data = '\n\n'.join(data[val_idx:])
    val_data = '\n\n'.join(data[:val_idx])
    train_path = f'train/train_{value_name}.txt'
    val_path = f'val/val_{value_name}.txt'
    with open(train_path, 'w', encoding='utf8') as f:
        f.write(train_data)
    with open(val_path, 'w', encoding='utf8') as f:
        f.write(val_data)
    return train_path, val_path

# split_dataset('pan.txt')
