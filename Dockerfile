# Use an official PyTorch image as a parent image
FROM pytorch/pytorch:1.10.0-cuda11.3-cudnn8-runtime

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app

RUN apt-get update && apt-get install -y libgl1-mesa-glx libglib2.0-0

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir ultralytics

# Make port 80 available to the world outside this container
EXPOSE 80

# Define environment variable
ENV NAME World

# Run train.py when the container launches
# CMD ["python", "train.py", "--model_name=yolov8n.pt"]
