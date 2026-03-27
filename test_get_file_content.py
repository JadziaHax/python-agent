from config import MAX_CHARS
from functions.get_file_content import get_file_content


def test_truncation(working_directory, file):
    file_content = get_file_content(working_directory, file)
    truncation_msg = f'[...File "{file}" truncated at {MAX_CHARS} characters]'

    truncation_msg_len = len(truncation_msg)

    is_correct_len = len(file_content) == MAX_CHARS + truncation_msg_len  # pyright: ignore [reportArgumentType]
    is_trunc_msg_end = file_content[-1 * truncation_msg_len :] == truncation_msg  # pyright: ignore [reportOptionalSubscript]
    return is_correct_len and is_trunc_msg_end


print(test_truncation("calculator", "lorem.txt"))
print(get_file_content("calculator", "main.py"))
print(get_file_content("calculator", "pkg/calculator.py"))
print(get_file_content("calculator", "/bin/cat"))
print(get_file_content("calculator", "pkg/does_not_exist.py"))
