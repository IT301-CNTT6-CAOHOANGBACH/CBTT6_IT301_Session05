"""Nghiệp vụ tách chuỗi tìm kiếm viết liền không dấu thành từ khóa, cho ô tìm kiếm của Điện Máy Xanh.

Khách hay gõ liền không dấu, ví dụ "tainghebluetooth". Hệ thống tách chuỗi thành dãy từ khóa có trong từ điển
(từ khóa là chuỗi chữ cái thường a-z). Một "cách tách" là một dãy từ khóa ghép lại đúng bằng chuỗi.
"""
import timeit
from functools import lru_cache

SAMPLE_KEYWORDS = ["tai", "nghe", "tainghe", "blue", "tooth", "bluetooth", "sac", "du", "phong", "duphong",
                   "sacduphong", "khong", "day", "khongday", "loa", "may", "tinh", "maytinh"]


def make_keywords():
    """Có sẵn. Trả về bản sao từ điển mẫu."""
    return SAMPLE_KEYWORDS[:]


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng, đổi chữ thường; chuỗi rỗng hoặc có ký tự ngoài a-z báo ValueError."""
    text = "".join(text.split()).lower()
    if not text or not all("a" <= ch <= "z" for ch in text):
        raise ValueError("Chuỗi chỉ được gồm chữ cái a-z không dấu")
    return text


def count_slow(text, keywords):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Số cách tách text thành dãy từ khóa trong keywords."""
    if text == "":
        return 1
    total = 0
    for word in keywords:
        if text.startswith(word):
            total += count_slow(text[len(word):], keywords)
    return total


def count_fast(text, keywords):
    """Cùng kết quả với count_slow; chuỗi 300 ký tự trong 1 giây. Không gọi count_slow, không làm đổi keywords."""
    # ways[i] lưu số cách tách phần text[i:] thành từ khóa.
    ways = [0] * (len(text) + 1)
    ways[len(text)] = 1

    for start in range(len(text) - 1, -1, -1):
        for word in keywords:
            if word and text.startswith(word, start):
                ways[start] += ways[start + len(word)]
    return ways[0]


def best_split(text, keywords):
    """Cách tách ít từ khóa nhất (list từ khóa); nhiều cách cùng số từ thì lấy cách nhỏ nhất khi so sánh hai list
    (so từng từ theo thứ tự chữ cái); không tách được trả None. Chuỗi 300 ký tự trong 1 giây."""
    # Lưu số từ tối thiểu và từ tiếp theo để tránh sao chép cả danh sách ở mỗi vị trí.
    word_counts = [None] * (len(text) + 1)
    chosen_words = [None] * (len(text) + 1)
    next_positions = [None] * (len(text) + 1)
    word_counts[len(text)] = 0

    for start in range(len(text) - 1, -1, -1):
        for word in keywords:
            if not word or not text.startswith(word, start):
                continue
            end = start + len(word)
            suffix_count = word_counts[end]
            if suffix_count is None:
                continue
            candidate_count = suffix_count + 1
            current_count = word_counts[start]
            if (current_count is None or candidate_count < current_count
                    or (candidate_count == current_count and word < chosen_words[start])):
                word_counts[start] = candidate_count
                chosen_words[start] = word
                next_positions[start] = end

    if word_counts[0] is None:
        return None

    result = []
    position = 0
    while position < len(text):
        result.append(chosen_words[position])
        position = next_positions[position]
    return result


def add_keyword(keywords, text):
    """Thêm từ khóa (chữ thường a-z, 2 đến 20 ký tự, chưa có) vào cuối từ điển, trả về từ khóa. Lỗi (từ điển giữ nguyên):
    "Từ khóa phải gồm 2 đến 20 chữ cái a-z", "Từ khóa <từ> đã có"."""
    try:
        word = "".join(text.split()).lower()
    except AttributeError:
        raise ValueError("Từ khóa phải gồm 2 đến 20 chữ cái a-z") from None
    if not 2 <= len(word) <= 20 or not all("a" <= ch <= "z" for ch in word):
        raise ValueError("Từ khóa phải gồm 2 đến 20 chữ cái a-z")
    if word in keywords:
        raise ValueError(f"Từ khóa {word} đã có")
    keywords.append(word)
    return word


def benchmark(repeats, number=1):
    """Với từng k trong repeats, chuỗi là "sacduphong" lặp k lần, từ điển mẫu: đo bằng timeit một lần count_slow và count_fast (ms).
    Trả về list bộ (k, ms bản cũ, ms bản mới)."""
    keywords = make_keywords()
    rows = []
    for repeat in repeats:
        text = "sacduphong" * repeat
        slow_ms = timeit.timeit(lambda: count_slow(text, keywords), number=number) * 1000
        fast_ms = timeit.timeit(lambda: count_fast(text, keywords), number=number) * 1000
        rows.append((repeat, slow_ms, fast_ms))
    return rows
