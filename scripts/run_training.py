import argparse
import sys

import requests


def main() -> None:
    parser = argparse.ArgumentParser(description="触发后端 YOLO 训练流程")
    parser.add_argument(
        "--api",
        default="http://127.0.0.1:8000/api/v1",
        help="后端 API 基地址",
    )
    args = parser.parse_args()

    api_base = args.api.rstrip("/")

    try:
        response = requests.post(f"{api_base}/training/run", timeout=60 * 15)
    except requests.RequestException as exc:
        print(f"请求失败：{exc}")
        sys.exit(1)

    if response.status_code != 200:
        print(f"训练触发失败：{response.status_code} {response.text}")
        sys.exit(1)

    data = response.json()
    print("训练成功:")
    print(f"- 权重路径: {data.get('weights_path')}")
    print(f"- 人工样本: {data.get('manual_samples')}")


if __name__ == "__main__":
    main()

