import random
import string


def generate_keys():
    # 定义字符集：字母和数字
    chars = string.ascii_letters + string.digits

    # 生成8位随机密钥
    key_length = 8
    encrypt_key = ''.join(random.choice(chars) for _ in range(key_length))
    decrypt_key = ''.join(random.choice(chars) for _ in range(key_length))

    # 打印密钥对
    print("en:", encrypt_key)
    print("de:", decrypt_key)


# 运行生成器
if __name__ == '__main__':
    generate_keys()