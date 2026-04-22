import requests
import warnings
import time


class Client:
    def __init__(
            self, api_key,
            endpoint='http://localhost/v1/chat-messages',
            retry=10,
            wait_time=40,
            mask=None,
    ):
        self.api_key = api_key
        self.endpoint = endpoint
        self.retry = retry
        self.wait_time = wait_time
        self.mask = mask

    @property
    def headers(self) -> dict:
        return {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

    def __send_request__(self, messages) -> requests.Response:
        payload = {
            "inputs": {},
            "query": messages,
            "response_mode": "blocking",  # 可改为 blocking 测试不同模式
            "conversation_id": "",  # 留空创建新会话
            "user": "tkh",
        }
        return requests.post(self.endpoint, headers=self.headers, json=payload)

    @staticmethod
    def __decode_request__(response: requests.Response) -> str:
        return response.json()['answer']

    def ask(self, query) -> str:
        response = self.__send_request__(
            messages=query
        )
        valid_flag = True
        if response.status_code == 200:
            ...
        else:
            warnings.warn(f"Request failed with status code {response.status_code}")
            print(response.json())
            valid_flag = False
            for i in range(self.retry):
                time.sleep(self.wait_time)
                response = self.__send_request__(
                    messages=query
                )
                if response.status_code == 200:
                    valid_flag = True
                    break
                else:
                    warnings.warn(f"Request retry attempt {i + 1} failed.")

        if not valid_flag:
            warnings.warn(f"Unable to acquire response from server after {self.retry + 1} times attempt.")
            return None
        answer = self.__decode_request__(response)

        return answer


if __name__ == '__main__':
    ...
