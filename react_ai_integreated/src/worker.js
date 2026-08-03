import { pipeline, env } from "@xenova/transformers";

// Skip local model check and use remote models from Hugging Face hub
env.allowLocalModels = false;

// Define the worker's logic
class SentimentAnalysisPipeline {
    static task = 'sentiment-analysis';
    static model = 'Xenova/distilbert-base-uncased-finetuned-sst-2-english';
    static instance = null;

    static async getInstance(progress_callback = null) {
        if (this.instance === null) {
            this.instance = pipeline(this.task, this.model, { progress_callback });
        }
        return this.instance;
    }
}

// Listen for messages from the main thread
self.addEventListener('message', async (event) => {
    const { text } = event.data;

    // Retrieve the sentiment-analysis pipeline. When called for the first time,
    // it will download the model and cache it for future use.
    const classifier = await SentimentAnalysisPipeline.getInstance(x => {
        // We also add a progress callback to the pipeline so that we can
        // track model loading.
        self.postMessage(x);
    });

    // Actually perform the classification
    const output = await classifier(text);

    // Send the output back to the main thread
    self.postMessage({
        status: 'complete',
        output: output,
    });
});
