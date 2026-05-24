import yaml


def load_config():
    with open("configs/target.yaml", "r") as file:
        config = yaml.safe_load(file)

    return config
