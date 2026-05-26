import dotenv

from server.defs import user_msg_prompt
from openai import OpenAI


base_url = dotenv.get_key(dotenv.find_dotenv(), "base_url")
api_key = dotenv.get_key(dotenv.find_dotenv(), "api_key")
model = dotenv.get_key(dotenv.find_dotenv(), "model")
_client = None


# 创建连接器
def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(base_url=base_url, api_key=api_key)
    return _client


def user_chat(messages: str, model: str = model, **kwargs):
    prompt = user_msg_prompt.copy() # 深拷贝
    prompt["content"] = messages
    # 构建prompt并调用OpenAI接口
    return get_client().chat.completions.create(
        model=model, messages=[prompt], **kwargs
    )


def chat_stream(messages: list, model: str = model, **kwargs):
    return get_client().chat.completions.create(
        model=model, messages=messages, stream=True, **kwargs
    )


def test_loaded():
    respone = user_chat("hello")
    
    print(respone.choices[0].message.content)
