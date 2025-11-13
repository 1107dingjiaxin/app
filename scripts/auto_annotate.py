import argparse
import sys

import requests


def main() -> None:
    parser = argparse.ArgumentParser(description="调用后端自动标注接口")
    parser.add_argument(
        "--api",
        default="http://127.0.0.1:8000/api/v1",
        help="后端 API 基地址",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="限制自动标注的图片数量",
    )
    args = parser.parse_args()

    api_base = args.api.rstrip("/")
    params = {}
    if args.limit is not None:
        params["limit"] = args.limit

    try:
        response = requests.post(f"{api_base}/annotations/auto", params=params, timeout=60 * 5)
    except requests.RequestException as exc:
        print(f"请求失败：{exc}")
        sys.exit(1)

    if response.status_code != 200:
        print(f"自动标注失败：{response.status_code} {response.text}")
        sys.exit(1)

    data = response.json()
    print(f"自动标注完成，处理图片数量：{data.get('processed')}")


if __name__ == "__main__":
    main()

