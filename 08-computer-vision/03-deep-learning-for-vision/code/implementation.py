def fpn_output_channels(in_channels_list: list[int], out_channels: int = 256) -> list[tuple[int, int]]:
    return [(c, out_channels) for c in in_channels_list]
