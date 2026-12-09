import json


def probe():
    return {
        "gpu": "RTX 2060 SUPER",
        "compute_capability": "7.5",
        "official_tela_supported": False,
        "status": "experimental_only",
        "notes": "see experiments/sm75/README.md",
    }


if __name__ == "__main__":
    print(json.dumps(probe(), ensure_ascii=False, indent=2))
