| Dataset | Model | Parameters | Train acc | Test acc | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| housing | decision tree | criterion=entropy, max_depth=3 | 0.904 | 0.832 | 0.881 | 0.755 | 0.813 |
| housing | decision tree | criterion=entropy, max_depth=5 | 0.951 | 0.822 | 0.860 | 0.755 | 0.804 |
| housing | decision tree | criterion=entropy, max_depth=10 | 1.000 | 0.832 | 0.848 | 0.796 | 0.821 |
| housing | decision tree | criterion=entropy, max_depth=20 | 1.000 | 0.822 | 0.816 | 0.816 | 0.816 |
| housing | decision tree | criterion=gini, max_depth=3 | 0.906 | 0.822 | 0.860 | 0.755 | 0.804 |
| housing | decision tree | criterion=gini, max_depth=5 | 0.948 | 0.802 | 0.809 | 0.776 | 0.792 |
| housing | decision tree | criterion=gini, max_depth=10 | 1.000 | 0.772 | 0.771 | 0.755 | 0.763 |
| housing | decision tree | criterion=gini, max_depth=20 | 1.000 | 0.772 | 0.760 | 0.776 | 0.768 |
| housing | SVM linear | C=1.0 | 0.889 | 0.861 | 0.818 | 0.918 | 0.865 |
| housing | SVM linear | C=0.01 | 0.844 | 0.832 | 0.776 | 0.918 | 0.841 |
| housing | SVM linear | C=100.0 | 0.886 | 0.861 | 0.830 | 0.898 | 0.863 |
| housing | SVM poly | degree=2, gamma=0.1 | 0.832 | 0.802 | 0.764 | 0.857 | 0.808 |
| housing | SVM poly | degree=3, gamma=0.1 | 0.928 | 0.832 | 0.820 | 0.837 | 0.828 |
| housing | SVM poly | degree=5, gamma=0.1 | 0.919 | 0.812 | 0.800 | 0.816 | 0.808 |
| housing | SVM rbf | gamma=0.001 | 0.807 | 0.792 | 0.733 | 0.898 | 0.807 |
| housing | SVM rbf | gamma=0.05 | 0.899 | 0.851 | 0.815 | 0.898 | 0.854 |
| housing | SVM rbf | gamma=1.0 | 0.980 | 0.851 | 0.815 | 0.898 | 0.854 |
| housing | SVM rbf | gamma=0.05, C=0.1 | 0.837 | 0.782 | 0.745 | 0.837 | 0.788 |
| housing | SVM rbf | gamma=0.05, C=10.0 | 0.948 | 0.871 | 0.875 | 0.857 | 0.866 |
| sleep | decision tree | criterion=entropy, max_depth=3 | 0.808 | 0.815 | 0.623 | 0.655 | 0.639 |
| sleep | decision tree | criterion=entropy, max_depth=5 | 0.835 | 0.836 | 0.721 | 0.559 | 0.630 |
| sleep | decision tree | criterion=entropy, max_depth=10 | 0.886 | 0.810 | 0.657 | 0.499 | 0.567 |
| sleep | decision tree | criterion=entropy, max_depth=20 | 0.993 | 0.767 | 0.536 | 0.511 | 0.523 |
| sleep | decision tree | criterion=gini, max_depth=3 | 0.826 | 0.836 | 0.741 | 0.523 | 0.613 |
| sleep | decision tree | criterion=gini, max_depth=5 | 0.835 | 0.835 | 0.739 | 0.521 | 0.611 |
| sleep | decision tree | criterion=gini, max_depth=10 | 0.917 | 0.798 | 0.622 | 0.489 | 0.548 |
| sleep | decision tree | criterion=gini, max_depth=20 | 0.997 | 0.770 | 0.543 | 0.497 | 0.519 |
| sleep | SVM linear | C=1.0 | 0.833 | 0.852 | 0.784 | 0.561 | 0.654 |
| sleep | SVM linear | C=0.01 | 0.834 | 0.851 | 0.794 | 0.541 | 0.644 |
| sleep | SVM linear | C=100.0 | 0.833 | 0.852 | 0.784 | 0.561 | 0.654 |
| sleep | SVM poly | degree=2, gamma=0.1 | 0.761 | 0.760 | 0.771 | 0.054 | 0.101 |
| sleep | SVM poly | degree=3, gamma=0.1 | 0.940 | 0.775 | 0.556 | 0.501 | 0.527 |
| sleep | SVM poly | degree=5, gamma=0.1 | 1.000 | 0.779 | 0.563 | 0.519 | 0.540 |
| sleep | SVM rbf | gamma=0.001 | 0.830 | 0.844 | 0.850 | 0.453 | 0.591 |
| sleep | SVM rbf | gamma=0.05 | 0.886 | 0.841 | 0.783 | 0.499 | 0.610 |
| sleep | SVM rbf | gamma=1.0 | 1.000 | 0.750 | 0.000 | 0.000 | 0.000 |
| sleep | SVM rbf | gamma=0.05, C=0.1 | 0.810 | 0.807 | 0.895 | 0.257 | 0.399 |
| sleep | SVM rbf | gamma=0.05, C=10.0 | 0.978 | 0.804 | 0.631 | 0.521 | 0.571 |
