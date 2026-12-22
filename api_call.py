import os
import requests # use browser via python
from dotenv import load_dotenv # read .env file
import argparse # 获取传入参数，如输入图片的路径等
import base64
import mimetypes # 根据文件扩展名获取MIME类型，如cat.jpg --> image/jpeg
from pathlib import Path # 把路径表示为一个对象
import sys


load_dotenv()

API_KEY = os.getenv("DEEPSEEK_API_KEY")
API_URL = "https://api.deepseek.com/chat/completions" #openai会帮忙拼接/chat/completions


headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type" : "application/json"
} # {} dict key:val
# 不能出现key

messages = [
    {"role":"system",
     "content":"你是一个专业、耐心的AI技术助手，回答尽量简洁清晰"
     }
] # [] list


def convert_image(image_path: Path, preview_length:int=100) -> None:
        # 在屏幕上展示的length 设置最多100；None 运行结束没有返回具体值，就会返回None，跟0、""空字符串区分开
        if not image_path.is_file():
             # is_file 是 Path 提供的，如果是文件就True
             raise ValueError(f"找不到图片文件:{image_path}") # raise 中断问题并报告错误
        mime_type,_ = mimetypes.guess_type(image_path.name)
        if mime_type is None or not mime_type.startswith("image/"):
             raise ValueError("无法从扩展名识别图片类型")
        if mime_type not in {"image/jpeg", "image/png", "image/gif", "image/webp"}:
             raise ValueError("请使用JPG/JPEG/PNG/GIF/WEBP图片")
        
        image_bytes = image_path.read_bytes()
        if not image_bytes:
             raise ValueError("图片文件为空")

        # bytes(01000001) - base64 encode - bytes
        base64_bytes = base64.b64encode(image_bytes) # base64 编码成只包含ascii字符
        base64_text = base64_bytes.decode("ascii") # 将bytes 解码为str，可以保存到文本/JSON里面
        preview = base64_text[:preview_length]
        suffix = "..." if len(base64_text) > preview_length else ""
        print(f"原始图片：{len(image_bytes):,}字节")
        print(f"Base64 预览{preview}{suffix}")

        # https://api-docs.deepseek.com/zh-cn/api/create-chat-completion.md#1 **`image_url`** 
        return  f"data:{mime_type};base64,{base64_text}" # base64 编码的 data URL（`data:image/jpeg;base64,...`）


def chat():
    print("助手已上线！输入'quit'退出对话。\n")

    while True:
        user_input = input("你：") # input 输出提示“你：” + 等待输入 + 把输入交回来
        if user_input.strip().lower() == "quit":
            break # strip 去掉空格，lower 转成小写
        if user_input.lower() == "/clear":
             del messages[1:]
             print("已清空历史信息\n")
        if not user_input:
             print("请输入问题")
             continue
        

    # n=0
    # while n<3:
        # n=n+1
        # break 不再执行while vs continue 跳出本轮循环 
    
        # path_input = input("图片完整路径（回车跳过):").strip().strip('"') # 去掉空格、换行跟双引号

        # 多张图片
        paths_input = input("图片完整路径，多张用空格分隔，回车跳过：")

        content = [{"type":"text", "text": user_input}]

        try:
             for path_input in paths_input.split(" "):
                  path_input = path_input.strip().strip('"')
                  if not path_input:
                       continue
                  data_url = convert_image(Path(path_input))
                  content.append({
                       "type":"image_url",
                       "image_url":{"url":data_url, "detail":"auto"},
                  })
        except(OSError, ValueError) as exc:
             print(f"图片处理失败：{exc}\n")
             continue

        # 单张图片 
        # if path_input:
        #     try:
        #         data_url = convert_image(Path(path_input))
        #     except (OSError, ValueError) as exc:
        #         print(f"图片处理失败：{exc}\n")
        #         continue
        #     content.append({
        #         "type":"image_url",
        #         "image_url":{"url":data_url, "detail":"auto"},
        #     })
        user_message = {"role":"user", "content":content}
                
            # if len(messages) > 5:
            #     messages.pop(1)
            # or MAX_HISTORY_TURNS = 3         
        # messages.append({"role":"user", "content":user_input}) # 把输入内容加进去list

        payload = {
            "model":"deepseek-flash",
            "messages":messages + [user_message], # list 拼接
            "temperature":0.3,
            "max_tokens":4096, # 1024会出现没有回复的情况
            "thinking":{"type":"enabled"},
            "reasoning_effort":"low",
            "image_url" : data_url # dict 用:
            #thinking enabled? https://api-docs.deepseek.com/zh-cn/api/create-chat-completion.md#1
        }

        try:
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            response.raise_for_status() # 返回状态码，比如401、429
            # print(response.raise_for_status())

            result = response.json() # 把JSON响应体解析成python对象

            assistant_reply = result["choices"][0]["message"]["content"] 
            # https://api-docs.deepseek.com/zh-cn/api/create-chat-completion.md#1 #### application/json
            # choices是一个列表，choices[0]就是里面的第一个元素

            print(f"\nAI:{assistant_reply}\n") # log

            messages.append({"role":"assistant","content":assistant_reply})

        except Exception as e:
            print(f"请求出错了:{e}") #{e}把变量的实际值内嵌进入string，如401 Client Error: Unauthorized for url: ...
            messages.pop() #删除请求失败这一轮的用户对话

if __name__ == '__main__':
    chat()
# 直接运行，是__main__;作为模块被导入，是chat；这里执行了判断，看是否是直接运行，避免被导入的时候就现场运行

# 记录最大上下文、记录每条请求花费的tokens、计算剩余的token budget，以及看maxTokens在这里面是如何起作用的

# 运行脚本
## py -m venv .venv
##.\.venv\Scripts\Activate.ps1
## pip install requests dotenv

# 图片payload
## 1. 编译与转化：base64
### 本地or上传到服务端
### JSON 只能装字符串、数字、布尔值这类文本形式的数据，不能直接装图片的原始二进制字节。


## 2. 图片transformer（多模态模型，inference，模态对齐）
### 图片 → 切成 14×14 patch → DeepSeek-ViT（32 层，2D RoPE）提取特征 → 3×3 下采样 + MLP 映射到语言维度 → 填入带学习分隔符的图像 span → 与文本嵌入合并送入语言模型
## 3. （不在payload）toolcall：MCP-call可以看图片的agent（GLM） GLM Vision MCP Server
