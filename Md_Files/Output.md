(.venv) PS C:\Users\netware\Desktop\agentic_ai\Day-11-Multi-Agent-Research-System> python -m pytest tests/test_analysis_agent.py tests/test_writer_agent.py -v
=============================================== test session starts ================================================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\netware\Desktop\agentic_ai\Day-11-Multi-Agent-Research-System\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\netware\Desktop\agentic_ai\Day-11-Multi-Agent-Research-System
plugins: anyio-4.16.0, langsmith-0.18.3
collected 15 items                                                                                                  

tests/test_analysis_agent.py::test_analysis_generates_analysis_and_insights PASSED                            [  6%]
tests/test_analysis_agent.py::test_analysis_rejects_empty_findings PASSED                                     [ 13%]
tests/test_analysis_agent.py::test_analysis_rejects_none_findings PASSED                                      [ 20%]
tests/test_analysis_agent.py::test_analysis_rejects_non_list_findings PASSED                                  [ 26%]
tests/test_analysis_agent.py::test_analysis_rejects_empty_finding PASSED                                      [ 33%]
tests/test_analysis_agent.py::test_analysis_rejects_unusable_findings PASSED                                  [ 40%]
tests/test_analysis_agent.py::test_analysis_removes_duplicate_statements PASSED                               [ 46%]
tests/test_writer_agent.py::test_writer_generates_complete_report PASSED                                      [ 53%]
tests/test_writer_agent.py::test_writer_rejects_empty_topic PASSED                                            [ 60%]
tests/test_writer_agent.py::test_writer_rejects_empty_research_findings PASSED                                [ 66%]
tests/test_writer_agent.py::test_writer_rejects_empty_finding PASSED                                          [ 73%]
tests/test_writer_agent.py::test_writer_rejects_empty_analysis PASSED                                         [ 80%]
tests/test_writer_agent.py::test_writer_rejects_empty_key_insights PASSED                                     [ 86%]
tests/test_writer_agent.py::test_writer_does_not_require_llm PASSED                                           [ 93%]
tests/test_writer_agent.py::test_writer_handles_missing_limitations PASSED                                    [100%]

================================================ 15 passed in 0.65s ================================================
(.venv) PS C:\Users\netware\Desktop\agentic_ai\Day-11-Multi-Agent-Research-System> 