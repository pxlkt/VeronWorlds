"""Make the room-picker tile from a native render of the station."""

from PIL import Image, ImageOps

with Image.open("views/StationSquare-sunset-0.png") as frame:
    ImageOps.fit(frame.convert("RGB"), (312, 162), Image.Resampling.LANCZOS).save(
        "thumbnail.png"
    )
