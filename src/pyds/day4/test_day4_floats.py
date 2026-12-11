# Day 4

## Floats

## Part A: three aliasing bugs

### Part A1: Confusion-matrix rows that are one row.

#### Buggy version of confusion_matrix that has aliasing issues when initializing the confusion matrix.
def confusion_matrix_buggy(
    y_true: list[int], y_pred: list[int], n_classes: int
) -> list[list[int]]:
    """Compute the confusion matrix for a multi-class classification problem.

    Args:
        y_true: A list of true class labels.
        y_pred: A list of predicted class labels.
        n_classes: The number of classes."""

    # Initialize the confusion matrix with zeros
    cm = [[0] * n_classes] * n_classes  # This creates aliasing issues

    # Populate the confusion matrix
    for true, pred in zip(y_true, y_pred):
        cm[true][pred] += 1

    return cm


#### Corrected version of confusion_matrix that avoids aliasing issues when initializing the confusion matrix.
def confusion_matrix(
    y_true: list[int], y_pred: list[int], n_classes: int
) -> list[list[int]]:
    """Compute the confusion matrix for a multi-class classification problem.

    Args:
        y_true: A list of true class labels.
        y_pred: A list of predicted class labels.
        n_classes: The number of classes."""

    # Initialize the confusion matrix with zeros
    cm = [[0 for _ in range(n_classes)] for _ in range(n_classes)]

    # Populate the confusion matrix
    for true, pred in zip(y_true, y_pred):
        cm[true][pred] += 1

    return cm


#### Test cases for confusion_matrix function


def test_confusion_matrix_buggy():
    # Test case 2: All predictions are correct
    y_true = [0, 1, 1]
    y_pred = [0, 1, 0]
    n_classes = 2
    cm = confusion_matrix_buggy(y_true, y_pred, n_classes)
    assert cm[0] is cm[1]  # Check that the first row is not an alias of the second row


def test_confusion_matrix():
    # Test case 2: All predictions are correct
    y_true = [0, 1, 1]
    y_pred = [0, 1, 0]
    n_classes = 2
    cm = confusion_matrix(y_true, y_pred, n_classes)
    assert (
        cm[0] is not cm[1]
    )  # Check that the first row is not an alias of the second row
    assert sum(map(sum, cm)) == len(
        y_true
    )  # Check that the sum of the confusion matrix equals the number of samples
