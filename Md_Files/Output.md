(.venv) PS C:\Users\netware\Desktop\agentic_ai\Day-04-Data-Analyst-Agent> pytest tests/test_data_loader.py tests/test_data_validator.py tests/test_data_profiler.py tests/test_data_quality.py -v
====================================================================================== test session starts ======================================================================================
platform win32 -- Python 3.11.9, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\netware\Desktop\agentic_ai\Day-04-Data-Analyst-Agent\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\netware\Desktop\agentic_ai\Day-04-Data-Analyst-Agent
plugins: anyio-4.16.0
collected 33 items                                                                                                                                                                               

tests/test_data_loader.py::test_load_csv PASSED                                                                                                                                            [  3%]
tests/test_data_loader.py::test_load_excel PASSED                                                                                                                                          [  6%]
tests/test_data_loader.py::test_load_uploaded_csv PASSED                                                                                                                                   [  9%]
tests/test_data_loader.py::test_unsupported_file PASSED                                                                                                                                    [ 12%]
tests/test_data_loader.py::test_missing_file PASSED                                                                                                                                        [ 15%]
tests/test_data_loader.py::test_empty_dataset PASSED                                                                                                                                       [ 18%]
tests/test_data_validator.py::test_valid_csv_file PASSED                                                                                                                                   [ 21%]
tests/test_data_validator.py::test_valid_uploaded_csv PASSED                                                                                                                               [ 24%]
tests/test_data_validator.py::test_unsupported_extension PASSED                                                                                                                            [ 27%]
tests/test_data_validator.py::test_missing_file PASSED                                                                                                                                     [ 30%]
tests/test_data_validator.py::test_empty_file PASSED                                                                                                                                       [ 33%]
tests/test_data_validator.py::test_file_size_limit PASSED                                                                                                                                  [ 36%]
tests/test_data_validator.py::test_uploaded_file_pointer_reset PASSED                                                                                                                      [ 39%]
tests/test_data_validator.py::test_invalid_size_configuration PASSED                                                                                                                       [ 42%]
tests/test_data_profiler.py::test_dataset_dimensions PASSED                                                                                                                                [ 45%]
tests/test_data_profiler.py::test_numerical_columns PASSED                                                                                                                                 [ 48%]
tests/test_data_profiler.py::test_categorical_columns PASSED                                                                                                                               [ 51%]
tests/test_data_profiler.py::test_numerical_statistics PASSED                                                                                                                              [ 54%]
tests/test_data_profiler.py::test_categorical_statistics PASSED                                                                                                                            [ 57%]
tests/test_data_profiler.py::test_column_data_types PASSED                                                                                                                                 [ 60%]
tests/test_data_profiler.py::test_memory_usage PASSED                                                                                                                                      [ 63%]
tests/test_data_profiler.py::test_empty_dataframe PASSED                                                                                                                                   [ 66%]
tests/test_data_profiler.py::test_invalid_input PASSED                                                                                                                                     [ 69%]
tests/test_data_profiler.py::test_missing_values_in_numerical_column PASSED                                                                                                                [ 72%]
tests/test_data_quality.py::test_missing_values_detection PASSED                                                                                                                           [ 75%]
tests/test_data_quality.py::test_duplicate_rows_detection PASSED                                                                                                                           [ 78%]
tests/test_data_quality.py::test_constant_columns_detection PASSED                                                                                                                         [ 81%]
tests/test_data_quality.py::test_high_cardinality_detection PASSED                                                                                                                         [ 84%]
tests/test_data_quality.py::test_quality_warnings PASSED                                                                                                                                   [ 87%]
tests/test_data_quality.py::test_good_quality_dataset FAILED                                                                                                                               [ 90%]
tests/test_data_quality.py::test_empty_dataframe PASSED                                                                                                                                    [ 93%]
tests/test_data_quality.py::test_invalid_input PASSED                                                                                                                                      [ 96%]
tests/test_data_quality.py::test_invalid_threshold PASSED                                                                                                                                  [100%]

=========================================================================================== FAILURES ============================================================================================
___________________________________________________________________________________ test_good_quality_dataset ___________________________________________________________________________________

    def test_good_quality_dataset():
        dataframe = pd.DataFrame({
            "Name": ["Amit", "Rahul", "Priya"],
            "Marks": [85, 75, 95]
        })
    
        result = DataQualityAnalyzer.analyze(dataframe)
    
>       assert result["quality_status"] == "Good"
E       AssertionError: assert 'Issues Found' == 'Good'
E         
E         - Good
E         + Issues Found

tests\test_data_quality.py:68: AssertionError
==================================================================================== short test summary info ====================================================================================
FAILED tests/test_data_quality.py::test_good_quality_dataset - AssertionError: assert 'Issues Found' == 'Good'
================================================================================= 1 failed, 32 passed in 10.16s =================================================================================
(.venv) PS C:\Users\netware\Desktop\agentic_ai\Day-04-Data-Analyst-Agent> 