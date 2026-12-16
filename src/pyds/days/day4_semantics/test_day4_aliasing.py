# Day 4

## Aliasing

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


def test_confusion_matrix_buggy() -> None:
    # Test case 2: All predictions are correct
    y_true = [0, 1, 1]
    y_pred = [0, 1, 0]
    n_classes = 2
    cm = confusion_matrix_buggy(y_true, y_pred, n_classes)
    assert cm[0] is cm[1]  # Check that the first row is not an alias of the second row


def test_confusion_matrix() -> None:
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


### Part A2: A "pure" transform that corrupts the raw data


#### Buggy version of pure_transform that has aliasing issues when transforming the data.
def clip_buggy(xs: list[float], lo: float, hi: float) -> list[float]:
    """Clip the values in xs to be within the range [lo, hi].

    Args:
        xs: A list of float values.
        lo: The lower bound for clipping.
        hi: The upper bound for clipping."""

    # Create a new list to hold the clipped values
    clipped = xs  # This creates aliasing issues

    # Clip the values
    for i, x in enumerate(xs):
        if x < lo:
            clipped[i] = lo
        elif x > hi:
            clipped[i] = hi
        else:
            clipped[i] = x

    return clipped


#### Corrected version of pure_transform that avoids aliasing issues when transforming the data.
def clip(xs: list[float], lo: float, hi: float) -> list[float]:
    """Clip the values in xs to be within the range [lo, hi].

    Args:
        xs: A list of float values.
        lo: The lower bound for clipping.
        hi: The upper bound for clipping."""

    # Create a new list to hold the clipped values
    clipped = [0.0 for _ in range(len(xs))]

    # Clip the values
    for i, x in enumerate(xs):
        if x < lo:
            clipped[i] = lo
        elif x > hi:
            clipped[i] = hi
        else:
            clipped[i] = x

    return clipped


#### Test cases for clip function


#### Test case for clip_buggy function
def test_clip_buggy() -> None:
    xs = [1.0, 2.0, 3.0, 4.0, 5.0]
    lo = 2.5
    hi = 4.5
    clipped = clip_buggy(xs, lo, hi)
    assert xs is clipped


#### Test case for clip function
def test_clip() -> None:
    xs = [1.0, 2.0, 3.0, 4.0, 5.0]
    lo = 2.5
    hi = 4.5
    clipped = clip(xs, lo, hi)
    assert xs is not clipped


### Part A3: An experiment variant that rewrites the baseline.

#### Buggy version of experiment that has aliasing issues that modifies the baseline.


def add_feature_buggy(
    groups: dict[str, list[str]], group: str, feature: str
) -> dict[str, list[str]]:
    """Add a feature to a group in the groups dictionary.

    Args:
        groups: A dictionary where keys are group names and values are lists of features.
        group: The name of the group to which the feature should be added.
        feature: The feature to add to the group."""

    # Create a new dictionary to hold the updated groups
    new_groups = groups  # This creates aliasing issues

    # Add the feature to the specified group
    if group in new_groups:
        new_groups[group].append(feature)
    else:
        new_groups[group] = [feature]

    return new_groups


#### Corrected version of experiment that avoids aliasing issues that modifies the baseline.
def add_feature(
    groups: dict[str, list[str]], group: str, feature: str
) -> dict[str, list[str]]:
    """Add a feature to a group in the groups dictionary.

    Args:
        groups: A dictionary where keys are group names and values are lists of features.
        group: The name of the group to which the feature should be added.
        feature: The feature to add to the group."""

    # Create a new dictionary to hold the updated groups
    new_groups = {k: v.copy() for k, v in groups.items()}

    # Add the feature to the specified group
    if group in new_groups:
        new_groups[group].append(feature)
    else:
        new_groups[group] = [feature]

    return new_groups


#### Test cases for add_feature function


##### Test case for add_feature_buggy function
def test_add_feature_buggy() -> None:
    base1 = {"numeric": ["age", "income"], "categorical": ["city"]}
    new_base = add_feature_buggy(base1, "numeric", "height")
    assert base1 is new_base  # Check that the original dictionary is modified


##### Test case for add_feature function
def test_add_feature() -> None:
    base1 = {"numeric": ["age", "income"], "categorical": ["city"]}
    new_base = add_feature(base1, "numeric", "height")
    assert base1 is not new_base  # Check that the original dictionary is not modified
