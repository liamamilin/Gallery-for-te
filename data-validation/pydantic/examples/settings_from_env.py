"""pydantic-settings：把环境变量解析成带类型校验的配置对象。

脚本内部自行设置环境变量，因此无需外部准备即可运行。
"""

import os

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    # 读取形如 MYAPP_DEBUG 的环境变量；也支持 .env 文件
    model_config = SettingsConfigDict(env_prefix="MYAPP_", env_file=".env", extra="ignore")

    debug: bool = False
    port: int = Field(default=8000, ge=1, le=65535)
    allowed_hosts: list[str] = ["localhost"]  # 环境变量里用 JSON 数组表示


def main() -> None:
    os.environ.update(
        {
            "MYAPP_DEBUG": "true",
            "MYAPP_PORT": "4201",
            "MYAPP_ALLOWED_HOSTS": '["example.com", "api.example.com"]',
        }
    )
    s = AppSettings()
    print(s)
    print("port 类型:", type(s.port).__name__)

    # 初始化参数优先级高于环境变量
    print("init 覆盖:", AppSettings(port=9000).port)

    os.environ["MYAPP_PORT"] = "99999"
    try:
        AppSettings()
    except ValidationError as exc:
        print("非法端口:", exc.errors()[0]["type"])


if __name__ == "__main__":
    main()
