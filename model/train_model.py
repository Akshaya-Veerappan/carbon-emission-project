import pandas as pd
from sklearn.tree import DecisionTreeRegressor
import pickle

# Load dataset
data = pd.read_csv('data/dataset.csv')

# Features and target
X = data.drop('emission', axis=1)
y = data['emission']

# Create model
model = DecisionTreeRegressor(max_depth=5)

# Train model
model.fit(X, y)

# Save model
with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Decision Tree Model trained successfully!")