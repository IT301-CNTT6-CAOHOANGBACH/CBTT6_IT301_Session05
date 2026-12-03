"""Minh họa functools.lru_cache với bài toán tách chuỗi."""
from functools import lru_cache
from timeit import timeit

from tach_tu_khoa import make_keywords


@lru_cache(maxsize=None)
def count_with_list(text, keywords):
    """Phiên bản sai để minh họa list không dùng được làm khóa cache."""
    if not text:
        return 1
    return sum(
        count_with_list(text[len(word):], keywords)
        for word in keywords
        if text.startswith(word)
    )


@lru_cache(maxsize=None)
def count_with_tuple(text, keywords):
    """Phiên bản đúng: tuple từ khóa là hashable nên dùng được làm khóa cache."""
    if not text:
        return 1
    return sum(
        count_with_tuple(text[len(word):], keywords)
        for word in keywords
        if text.startswith(word)
    )


def make_cached_counter(keywords, maxsize):
    """Tạo bộ đếm có kích thước cache tùy chọn để so sánh hiệu năng."""
    @lru_cache(maxsize=maxsize)
    def count_suffix(suffix):
        if not suffix:
            return 1
        return sum(
            count_suffix(suffix[len(word):])
            for word in keywords
            if suffix.startswith(word)
        )

    return count_suffix


def main():
    keywords = tuple(make_keywords())
    text = "sacduphong" * 10

    try:
        count_with_list(text, list(keywords))
    except TypeError as error:
        print(f"Lỗi khi truyền list: {error}")

    print("Sửa bằng tuple:")
    print(f"Số cách tách: {count_with_tuple(text, keywords)}")
    print(f"cache_info(): {count_with_tuple.cache_info()}")

    for maxsize in (None, 2):
        counter = make_cached_counter(keywords, maxsize)
        elapsed_ms = timeit(lambda: counter(text), number=1) * 1000
        print(f"maxsize={maxsize}: {elapsed_ms:.3f} ms")


if __name__ == "__main__":
    main()
