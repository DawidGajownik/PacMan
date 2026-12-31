from pygame import Surface
color_background = bytearray((0x00, 0x00, 0x00, 0xFF))
color_wall = bytearray((0x99, 0x99, 0x99, 0xFF))
color_block = bytearray((0xff, 0xff, 0xff, 0xFF))


class Image:
    """Images class"""
    def __init__(self, surface: Surface):
        """Init"""
        self.__pic_map: bytearray
        self.__black_map = (
            bytearray(color_wall) *
            surface.get_width() *
            surface.get_height()
        )

    @property
    def pic_map(self) -> bytearray:
        """Returns whole map"""
        return self.__pic_map

    @property
    def black_map(self) -> bytearray:
        """Returns blacked map"""
        return self.__black_map

    def fill_map_black(self) -> None:
        """Filling whole map with black color."""
        self.__pic_map = self.__black_map

    def fill(self, beg: int, end: int, content: bytearray) -> None:
        """Filling map in given coords by given bytearray."""
        self.__pic_map[beg:end] = content
