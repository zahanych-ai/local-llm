"""The models in models.toml, with their files looked up in the Hugging Face cache."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

SETTINGS = Path(__file__).with_name("models.toml")
CACHE = Path.home() / ".cache/huggingface/hub"


@dataclass(frozen=True)
class Model:
    name: str
    repo: str
    files: dict[str, str]  # llama-server flag -> file name in the repo
    args: list[str]
    sampling: dict[str, float]
    slots: int  # requests answered at once in the benchmark
    context: int  # tokens shared by all slots in the benchmark
    vram_mib: int  # free GPU memory needed to load it

    def server_args(self) -> list[str]:
        file_args = [arg for flag, name in self.files.items() for arg in (flag, self._path(name))]
        sampling = [
            arg
            for name, value in self.sampling.items()
            for arg in (f"--{name.replace('_', '-')}", str(value))
        ]
        return [*file_args, *self.args, *sampling]

    def _path(self, name: str) -> str:
        snapshots = CACHE / f"models--{self.repo.replace('/', '--')}" / "snapshots"
        found = sorted(snapshots.glob(f"*/{name}"))
        if not found:
            raise FileNotFoundError(f"{name} is not downloaded. Get it from {self.repo}.")
        return str(found[-1])


def model_names() -> list[str]:
    return list(tomllib.loads(SETTINGS.read_text()))


def load_model(name: str) -> Model:
    return Model(name=name, **tomllib.loads(SETTINGS.read_text())[name])
