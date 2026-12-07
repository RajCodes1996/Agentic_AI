
from pathlib import Path
from typing import Union, BinaryIO

import pandas as pd


class DataLoadError(Exception):
    """Custom exception for dataset loading failures."""
    pass


class DataLoader:
    """Loads CSV and Excel datasets into Pandas DataFrames."""

    SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}

    @staticmethod
    def load_dataset(
        file: Union[str, Path, BinaryIO]
    ) -> pd.DataFrame:
        """
        Load a CSV or Excel file into a Pandas DataFrame.

        Args:
            file: File path or uploaded binary file.

        Returns:
            pd.DataFrame: Loaded dataset.

        Raises:
            DataLoadError: If loading fails.
        """

        try:
            # Determine file extension
            if isinstance(file, (str, Path)):
                file_path = Path(file)

                if not file_path.exists():
                    raise DataLoadError(
                        f"File not found: {file_path}"
                    )

                extension = file_path.suffix.lower()

                source = file_path

            else:
                filename = getattr(file, "name", None)

                if not filename:
                    raise DataLoadError(
                        "Uploaded file must have a filename."
                    )

                extension = Path(filename).suffix.lower()
                source = file

                # Reset uploaded file pointer
                if hasattr(source, "seek"):
                    source.seek(0)

            # Validate extension
            if extension not in DataLoader.SUPPORTED_EXTENSIONS:
                raise DataLoadError(
                    f"Unsupported file format: {extension}"
                )

            # Load CSV
            if extension == ".csv":

                encodings = ["utf-8-sig", "utf-8", "cp1252"]

                for encoding in encodings:
                    try:
                        dataframe = pd.read_csv(
                            source,
                            encoding=encoding
                        )
                        break

                    except UnicodeDecodeError:
                        if hasattr(source, "seek"):
                            source.seek(0)

                else:
                    raise DataLoadError(
                        "Unable to decode CSV file."
                    )

            # Load modern Excel
            elif extension == ".xlsx":
                dataframe = pd.read_excel(
                    source,
                    engine="openpyxl"
                )

            # Load legacy Excel
            else:
                dataframe = pd.read_excel(
                    source,
                    engine="xlrd"
                )

            # Validate loaded dataset
            if dataframe.empty:
                raise DataLoadError(
                    "The uploaded dataset is empty."
                )

            if len(dataframe.columns) == 0:
                raise DataLoadError(
                    "The dataset contains no columns."
                )

            return dataframe

        except DataLoadError:
            raise

        except FileNotFoundError as error:
            raise DataLoadError(
                f"File not found: {error}"
            ) from error

        except ImportError as error:
            raise DataLoadError(
                f"Missing dependency: {error}"
            ) from error

        except Exception as error:
            raise DataLoadError(
                f"Failed to load dataset: {error}"
            ) from error
