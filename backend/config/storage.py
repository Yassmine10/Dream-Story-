from pathlib import PurePosixPath

import cloudinary
import cloudinary.uploader
from cloudinary import CloudinaryImage
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class CloudinaryMediaStorage(Storage):
    """Store uploaded catalogue images in Cloudinary's free media service."""

    def _save(self, name, content):
        cloudinary.config(secure=True)
        public_id = str(PurePosixPath(name).with_suffix(""))
        content.seek(0)
        result = cloudinary.uploader.upload(
            content,
            public_id=public_id,
            resource_type="image",
            overwrite=True,
            unique_filename=False,
            use_filename=False,
        )
        return result["public_id"]

    def _open(self, name, mode="rb"):
        raise NotImplementedError("Les photos sont servies par Cloudinary.")

    def exists(self, name):
        return False

    def url(self, name):
        cloudinary.config(secure=True)
        return CloudinaryImage(name).build_url(secure=True)

    def delete(self, name):
        cloudinary.uploader.destroy(name, resource_type="image", invalidate=True)
