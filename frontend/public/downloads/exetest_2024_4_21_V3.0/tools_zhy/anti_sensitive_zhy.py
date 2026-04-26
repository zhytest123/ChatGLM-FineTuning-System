import re
import random
import string

class AntiSensitive:
    def __init__(self, keywords_file, flags):
        self.keywords_file = keywords_file
        self.flags = flags

    def re_replaces(self, input_str, pattern, replacement, flag=True):
        if flag:
            return re.sub(pattern, replacement, input_str, flags=re.I)
        return input_str

    def obfuscate_password(self, input_str, keyword):
        pattern = f"{re.escape(keyword)}(.+)"
        match = re.search(pattern, input_str, flags=re.IGNORECASE)
        
        if match:
            original_key = match.group(1)
            obfuscated_key = ''.join([char + ''.join(random.choices(string.ascii_letters, k=random.randint(1, 3))) for char in original_key])
            replacement = f"{keyword}{obfuscated_key}"
            input_str = self.re_replaces(input_str, pattern, replacement)
        
        return input_str

    def safe_words_replace(self, text):
        try:
            with open(self.keywords_file, 'r', encoding='utf-8') as lines:
                safe_words = [line.strip() for line in lines]
        except Exception as e:
            print(f"Error reading keywords file: {e}")
            safe_words = []

        for ele in safe_words:
            if ele.lower() in text.lower():
                text = self.obfuscate_password(text, ele)
                
        return text

    def process_text(self, text):
        text = self.re_replaces(text, r'((2(5[0-5]|[0-4][0-9]))|[0-1]?[0-9]{1,2})(\.((2(5[0-5]|[0-4][0-9]))|[0-1]?[0-9]{1,2})){3}', "IPADDRESS_WARNING", self.flags.get('ip', False))
        text = self.re_replaces(text, r'\b(([\w-]+://?|www[.])[^\s()<>]+(?:[\w\d]+[\w\d]+|([^[:punct:]\s]|/)))', "AN_URL", self.flags.get('url', False))
        text = self.re_replaces(text, r'0?(13|14|15|18|17)[0-9]{9}', "AN_PHONE_NUMBER", self.flags.get('phone', False))
        text = self.re_replaces(text, r'[0-9-()（）]{7,18}', "FIXED_LINE", self.flags.get('fixed_line', False))
        text = self.re_replaces(text, r'\w[-\w.+]*@([A-Za-z0-9][-A-Za-z0-9]+\.)+[A-Za-z]{2,14}', "AN_EMAIL", self.flags.get('email', False))
        text = self.re_replaces(text, r'\d{17}[\d|x]|\d{15}', "PERSONAL_ID", self.flags.get('personal_id', False))

        if self.flags.get('keywords', False):
            text = self.safe_words_replace(text)

        return text
