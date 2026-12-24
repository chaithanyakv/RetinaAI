import tensorflow as tf
import numpy as np
import cv2
import matplotlib.pyplot as plt
def generate_gradcam(model, image, last_conv_layer_name):

    model(image)

    grad_model = tf.keras.models.Model(
        inputs=model.inputs,
        outputs=[
            model.get_layer(last_conv_layer_name).output,
            model.outputs[0]
        ]
    )

    with tf.GradientTape() as tape:
        conv_outputs, predictions = grad_model(image)
        predicted_class = tf.argmax(predictions[0])

        loss = predictions[:, predicted_class]

    grads = tape.gradient(loss, conv_outputs)

    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

    conv_outputs = conv_outputs[0]

    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)

    heatmap = tf.maximum(heatmap, 0)
    heatmap = heatmap / (tf.reduce_max(heatmap) + 1e-8)

    return heatmap.numpy(), int(predicted_class.numpy())
def display_gradcam(original_image, heatmap):

    heatmap = cv2.resize(
        heatmap,
        (original_image.shape[1], original_image.shape[0])
    )

    heatmap = np.uint8(255 * heatmap)

    heatmap_color = cv2.applyColorMap(
        heatmap,
        cv2.COLORMAP_JET
    )

    overlay = cv2.addWeighted(
        original_image,
        0.6,
        heatmap_color,
        0.4,
        0
    )

    plt.figure(figsize=(10, 5))

    plt.subplot(1, 2, 1)
    plt.imshow(cv2.cvtColor(original_image, cv2.COLOR_BGR2RGB))
    plt.title("Original Retinal Image")
    plt.axis("off")

    plt.subplot(1, 2, 2)
    plt.imshow(cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB))
    plt.title("Grad-CAM Heatmap")
    plt.axis("off")

    plt.tight_layout()
    plt.savefig("gradcam/gradcam_result.png", bbox_inches="tight")
    plt.show()

if __name__ == "__main__":

    model = tf.keras.models.load_model(
        "models/diabetic_retinopathy_cnn_augmented.keras"
    )

    image_path = "dataset/train_images/000c1434d8d7.png"

    original_image = cv2.imread(image_path)

    resized_image = cv2.resize(original_image, (224, 224))

    image = resized_image.astype(np.float32) / 255.0

    image = np.expand_dims(image, axis=0)

    heatmap, predicted_class = generate_gradcam(
        model,
        image,
        "conv2d_3"
    )

    print("Predicted class:", predicted_class)

    display_gradcam(original_image, heatmap)    
