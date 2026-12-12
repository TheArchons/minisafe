def human_readable_bytes(bytes: int):
    sizes = ["B", "KB", "MB", "GB", "TB"]  # I wouldn't use this to upload anything a petabyte large

    for unit in sizes[:-1]:
        if bytes < 1000:
            return f"{bytes} {unit}"

        bytes //= 1000

    return f"{bytes} {sizes[-1]}"
