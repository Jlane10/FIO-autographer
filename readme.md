FIO Autographer: Automated Storage Performance Visualization
FIO Autographer is a Python-based visualization suite designed to convert Flexible I/O Tester (FIO) JSON outputs into professional, high-resolution performance graphs. It automates the parsing of complex nested JSON data and provides a standardized graphing interface for storage benchmarking.

CORE CAPABILITIES
The tool currently generates five distinct types of performance visualizations:

Bandwidth Errorbars: Displays average, minimum, and maximum bandwidth (Kbytes/sec) for both Read and Write operations.

IOPS Errorbars: Visualizes Input/Output operations per second with mean and range indicators.

Completion Latency Histograms: Graphs the frequency of completion latency measurements (ns) with integrated outlier filtering (standard deviation based).

Percentile Latency Bar Graphs: Provides a clear breakdown of latency distributions across nanosecond, microsecond, and millisecond buckets.

Completion Latency Percentile Lines: Tracks the progression of completion latency across specific percentile benchmarks.

ARCHITECTURE & EXTENSIBILITY
The engine is built on a robust inheritance model using the FioBase class. This allows for rapid development of new visualization types. By inheriting from FioBase, you can easily add support for new FIO metrics (such as CPU side-effects or disk utility) by simply defining:

The data location within the FIO JSON.

The specific parse logic for that metric.

The preferred Matplotlib style.

PREREQUISITES
The following Python packages are required to handle the data transformation and rendering:

dacite: For type-safe conversion of JSON dicts to Python Dataclasses.

pandas: For data manipulation and frame management.

matplotlib: For high-fidelity image output.

numpy: For numerical range and errorbar calculations.

USAGE
Place your FIO output files (.json) in the same directory as the script.

Run the autographer:
python fio_autographer.py

The tool will automatically filter all valid FIO files in the directory and output corresponding .png images for every job detected.