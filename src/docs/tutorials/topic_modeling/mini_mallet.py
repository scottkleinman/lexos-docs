"""mini_mallet.py.

This module is designed to provide a simplified interface for creating, saving, and loading Mallet topic models using the Lexos library.

As much as possible, it tries to combine more functionality into a single, easy-to-use interface for handling Mallet topic models. This will hopefully form the basis of a backend for an executable app.
"""

import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path

from IPython.display import FileLink
from lexos import Loader, Mallet
from lexos.exceptions import LexosException
from wasabi import msg

# # Setup processing environment
# sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# # Install Lexos and PyRmallet
# su.check_call([sys.executable, "-m", "pip", "install", "lexos"])
# su.check_call([sys.executable, "-m", "pip", "install", "pyrmallet"])

# By default, relative to the directory from which the app is launched
CORPUS_DIR = "./corpus"
MODEL_DIR = "./model"


@dataclass
class Corpus:
    """Class representing a text corpus for Mallet topic modeling."""

    corpus_dir: str = CORPUS_DIR
    data_path: str = None
    docs: list[str] = None
    names: list[str] = None

    def __post_init__(self):
        """Initialize the corpus by setting paths and preparing the corpus directory."""
        self.data_path = Path(self.data_path)
        self.corpus_dir = Path(self.corpus_dir)
        # Clear the corpus_dir if it exists or create it if it does not
        if self.corpus_dir.exists():
            shutil.rmtree(self.corpus_dir)
        self.corpus_dir.mkdir(parents=True, exist_ok=True)
        if self.data_path:
            # Load the zip archive via the Lexos IO loader so zip files are detected automatically
            try:
                loader = Loader()
                loader.load(self.data_path.resolve())
                self.docs = loader.texts
                self.names = loader.names
                # Write the texts to the data_path using the loader.names as filenames
                for name, text in zip(loader.names, loader.texts):
                    with open(Path(self.corpus_dir) / name, "w") as f:
                        f.write(text)
                msg.good(f"Success! Loaded {len(self.docs)} documents.")
            except LexosException as e:
                msg.fail(f"Failed to load corpus: {e}")


# Configure the path to your model_dir and Mallet binary
def create_model(corpus: Corpus, model_dir: str):
    """Create a Mallet model using the provided corpus and model directory."""
    model = Mallet(
        model_dir=model_dir, path_to_mallet="~/mallet/bin/mallet", backend="pyrmallet"
    )
    # Import the training data into the Mallet model
    model.import_data(training_data=corpus.docs)
    return model


def save_model(filename: str, model_dir: str = "content/mallet_model"):
    """Save the Mallet model by creating a zip archive of the model directory."""
    shutil.make_archive(filename, "zip", "content/mallet_model")
    # Trigger the browser to download the zipped model
    FileLink("content/mallet_model.zip")


def load_model(path: str, model_dir: str = "content/mallet_model"):
    """Load a previously saved Mallet model from a zip archive."""
    with zipfile.ZipFile(path, "r") as zip_ref:
        zip_ref.extractall(model_dir)
    model = Mallet(
        model_dir=model_dir, path_to_mallet="~/mallet/bin/mallet", backend="pyrmallet"
    )
    return model
