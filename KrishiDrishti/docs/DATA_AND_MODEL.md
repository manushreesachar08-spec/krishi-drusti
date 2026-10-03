# Data and Model Contract

## Dataset
Primary: PlantVillage.
Secondary validation: PlantDoc and fresh phone images.

References:
- https://data.mendeley.com/datasets/tywbtsjrjv/1
- https://www.tensorflow.org/datasets/catalog/plant_village
- https://github.com/pratikkayal/PlantDoc-Dataset

## Runtime rule
The application must load a trained model artifact. It must not download/train the full dataset at startup.

## Prediction contract
Input:
- image bytes/file
- optional crop selection

Output:
- crop
- predicted_label
- confidence
- top_k optional
- model_version
- timestamp

## Confidence
Threshold is configurable.
Example starting threshold: 0.60.
Do not call the output a confirmed diagnosis.

## Model acceptance
Before replacing the model:
- run test set evaluation
- record metrics
- test several phone photographs
- check obvious failure cases
- update model version in STATE.md
