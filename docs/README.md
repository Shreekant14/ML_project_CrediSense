# CrediSense project notes

The current simplified application has four screens: Overview, Dataset, Prediction, and History. It uses one fixed Random Forest classifier. Older database tables are retained to avoid deleting previously stored project data, but the previous role-based workflow is no longer part of the user interface or exposed API router set.

The model target is `SeriousDlqin2yrs`, which represents serious delinquency within the dataset's two-year observation period. Do not describe the result as a loan approval decision or a general loan-default probability.
