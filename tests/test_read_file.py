from loader.read_file import folder_parser

def test_folder_parser():
    list_docText = folder_parser(path="tests/test_data")
    assert len(list_docText) == 2