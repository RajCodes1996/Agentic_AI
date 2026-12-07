
from pathlib import Path
from typing import Union, BinaryIO

from config.settings import (
    ALLOWED_EXTENSIONS,
    MAX_UPLOAD_SIZE_MB
)


class DataValidationError(Exception):
    """Custom exception for dataset validation failures."""
    pass


class DataValidator:
    """Validates uploaded dataset files before processing."""

    @staticmethod
    def validate_file(
        file: Union[str, Path, BinaryIO],
        max_size_mb: int = MAX_UPLOAD_SIZE_MB
    ) -> bool:
        """
        Validate file existence, extension and size.

        Args:
            file: File path or uploaded binary file.
            max_size_mb: Maximum permitted file size in MB.

        Returns:
            bool: True when validation succeeds.

        Raises:
            DataValidationError: When validation fails.
        """

        if max_size_mb <= 0:
            raise ValueError("Maximum file size must be positive.")

        # ----------------------------------
        # Validate file path
        # ----------------------------------

        if isinstance(file, (str, Path)):

            file_path = Path(file)

            if not file_path.exists():
                raise DataValidationError(
                    f"File does not exist: {file_path}"
                )

            if not file_path.is_file():
                raise DataValidationError(
                    "The provided path is not a file."
                )

            extension = file_path.suffix.lower()
            file_size = file_path.stat().st_size

        # ----------------------------------
        # Validate uploaded binary file
        # ----------------------------------

        else:

            filename = getattr(file, "name", None)

            if not filename:
                raise DataValidationError(
                    "Uploaded file must have a filename."
                )

            extension = Path(filename).suffix.lower()

            if not hasattr(file, "read") or not hasattr(file, "seek"):
                raise DataValidationError(
                    "Uploaded file must be a readable, seekable file."
                )

            try:
                file.seek(0, 2)
                file_size = file.tell()
                file.seek(0)

            except (OSError, ValueError) as error:
                raise DataValidationError(
                    "Unable to determine uploaded file size."
                ) from error

        # ----------------------------------
        # Validate extension
        # ----------------------------------

        if extension not in ALLOWED_EXTENSIONS:
            raise DataValidationError(
                f"Unsupported file extension: {extension}"
            )

        # ----------------------------------
        # Validate empty file
        # ----------------------------------

        if file_size == 0:
            raise DataValidationError(
                "Uploaded file is empty."
            )

        # ----------------------------------
        # Validate file size
        # ----------------------------------

        max_size_bytes = max_size_mb * 1024 * 1024

        if file_size > max_size_bytes:
            raise DataValidationError(
                f"File exceeds the maximum allowed size "
                f"of {max_size_mb} MB."
            )

        return True