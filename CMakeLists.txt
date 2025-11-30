cmake_minimum_required(VERSION 3.18)
project(blockreduce_bench LANGUAGES CXX CUDA)

find_package(CUDAToolkit REQUIRED)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CUDA_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CUDA_STANDARD_REQUIRED ON)

set(CMAKE_POSITION_INDEPENDENT_CODE ON)

add_library(blockreduce_common INTERFACE)
target_include_directories(blockreduce_common INTERFACE ${CMAKE_CURRENT_SOURCE_DIR}/src)

add_library(blockreduce_runner STATIC
  src/bench/benchmark_runner.cu
)
target_link_libraries(blockreduce_runner PUBLIC blockreduce_common)
set_target_properties(blockreduce_runner PROPERTIES
  CUDA_ARCHITECTURES native
)

add_executable(blockreduce_bench src/bench/main_blockreduce_bench.cu)
target_link_libraries(blockreduce_bench PRIVATE blockreduce_runner blockreduce_common)
set_target_properties(blockreduce_bench PROPERTIES
  CUDA_ARCHITECTURES native
  RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
)

add_executable(test_benchmark_cli tests/benchmark_cli_tests.cpp)
target_link_libraries(test_benchmark_cli PRIVATE blockreduce_common)

add_executable(test_variance_flag tests/unit/test_variance_flag.cpp)
target_link_libraries(test_variance_flag PRIVATE blockreduce_common)

add_executable(test_parse_sizes tests/unit/test_parse_sizes.cpp)
target_link_libraries(test_parse_sizes PRIVATE blockreduce_common)

add_executable(test_blockreduce_cli_integration tests/integration/test_blockreduce_cli.cpp)
target_link_libraries(test_blockreduce_cli_integration PRIVATE blockreduce_runner blockreduce_common CUDA::cudart)
set_target_properties(test_blockreduce_cli_integration PROPERTIES
  CUDA_ARCHITECTURES native
)

add_executable(test_blockreduce_no_gpu tests/integration/test_blockreduce_no_gpu.cpp)
target_link_libraries(test_blockreduce_no_gpu PRIVATE blockreduce_runner blockreduce_common CUDA::cudart)
set_target_properties(test_blockreduce_no_gpu PROPERTIES
  CUDA_ARCHITECTURES native
)

find_package(Python3 COMPONENTS Interpreter)

enable_testing()
add_test(NAME benchmark_cli_header COMMAND test_benchmark_cli)
add_test(NAME variance_flag_logic COMMAND test_variance_flag)
add_test(NAME parse_sizes_validation COMMAND test_parse_sizes)
add_test(NAME blockreduce_cli_integration COMMAND test_blockreduce_cli_integration)
add_test(NAME blockreduce_no_gpu COMMAND test_blockreduce_no_gpu)
if (Python3_Interpreter_FOUND)
  add_test(NAME blockreduce_plot_visualization
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/visualization/test_blockreduce_plot.py
  )
  add_test(NAME blockreduce_report_generation
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/report/test_blockreduce_report.py
  )
  set_tests_properties(blockreduce_plot_visualization blockreduce_report_generation
    PROPERTIES
      WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
      ENVIRONMENT "PYTHONPATH=${CMAKE_CURRENT_SOURCE_DIR}"
  )
endif()
