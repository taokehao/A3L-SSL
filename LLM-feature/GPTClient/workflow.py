from client import Client
from prompt import REQUEST_TEMPLATE_Oxyhalide
import json
import re

class Workflow:
    def __init__(
            self,
            formula,
            space_group,
            client: Client
    ):
        self.formula = formula
        self.space_group = space_group
        self.client = client

    def json_export(self, answer: str) -> dict:
        try:
            match = re.search(r"```json?\s*(.*?)\s*```", answer, re.DOTALL)

            if match:
                # 如果找到了代码块，提取中间的内容
                json_str = match.group(1)
            else:
                # 如果没找到代码块，假设整个文本就是 JSON
                json_str = answer.strip()

            # 2. 将字符串解析为 Python 字典
            data = json.loads(json_str)
            return data
        except json.JSONDecodeError as e:
            print(f"解析失败: JSON 格式错误 - {e}")
            return None

        except Exception as e:
            print(f"发生未知错误: {e}")
            return None

    def run(self):
        query = REQUEST_TEMPLATE_Oxyhalide.replace("{formula}", self.formula).replace("{space_group}", self.space_group)
        answer = self.client.ask(query)
        json_data = self.json_export(answer)

        return answer, json_data






