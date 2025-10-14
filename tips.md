# How to Train with GPUs on Vertex AI

To train your model on a GPU, you'll need to request a quota increase for the specific GPU type you want to use in your desired region. Here are the steps:

1.  **Check Your Current Quotas:**
    *   Go to the [Quotas page](https://console.cloud.google.com/iam-admin/quotas) in the Google Cloud Console.
    *   Filter by the "Vertex AI API" service and your desired region (e.g., `us-central1`).
    *   Look for the specific GPU quota you want to use (e.g., "Custom model training NVIDIA T4 GPUs per region").

2.  **Request a Quota Increase:**
    *   If your current quota is 0 or too low, select the checkbox next to the quota and click "Edit Quotas".
    *   Fill out the form with your requested limit and a brief justification (e.g., "Training a custom object detection model").
    *   Quota increase requests are usually processed within a few business days.

3.  **Update Your Training Job Request:**
    *   Once your quota is approved, you can resubmit the training job with the GPU specification.
