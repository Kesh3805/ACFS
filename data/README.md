# Example dataset configuration for DVC

# This file demonstrates how to configure datasets with DVC
# Replace with your actual dataset paths and configurations

# Image dataset
/add data/images/train/ai_generated
/add data/images/train/human_created
/add data/images/val/ai_generated
/add data/images/val/human_created

# Text dataset
/add data/text/train.csv
/add data/text/val.csv

# To use DVC:
# 1. Add your dataset:
#    dvc add data/images
#    dvc add data/text
#
# 2. Track with Git:
#    git add data/images.dvc data/text.dvc .gitignore
#    git commit -m "Add dataset tracking"
#
# 3. Push to remote storage:
#    dvc remote add -d storage s3://your-bucket/path
#    dvc push
#
# 4. Pull on another machine:
#    dvc pull
