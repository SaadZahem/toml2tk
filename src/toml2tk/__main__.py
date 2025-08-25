import argparse
import pathlib

from .builder import FormBuilder

parser = argparse.ArgumentParser(description="Open a tkinter window from a toml file.")

parser.add_argument(
    "-f",
    "--file",
    type=pathlib.Path,
    default=pathlib.Path(__file__).parent / "../../examples/helloworld.toml",
    help="The toml file to try. Default to hello world example",
)
parser.add_argument(
    "-v",
    "--verbose",
    action="store_true",
    help="Increase output verbosity.",
)

args = parser.parse_args()

FormBuilder().load_form_from(args.file)
