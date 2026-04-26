import random
import uuid


def generate_random_number(num_digits):
    lower_bound = 10 ** (num_digits - 1)  # 计算下界
    upper_bound = 10 ** num_digits - 1  # 计算上界
    return random.randint(lower_bound, upper_bound)


def random_num():
    random.seed()
    base_uuid = uuid.uuid4()
    uuid_integer = int(base_uuid)
    random.seed(uuid_integer)
    random_number = generate_random_number(5)
    return random_number
