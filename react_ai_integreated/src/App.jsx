import { useState, useEffect, useRef, useCallback } from 'react'
import './App.css'

function App() {
  // Model loading state
  const [ready, setReady] = useState(null);
  const [disabled, setDisabled] = useState(false);
  const [progress, setProgress] = useState(0);

  // Input and output state
  const [input, setInput] = useState('I love learning how to integrate AI with React!');
  const [result, setResult] = useState(null);

  // Create a reference to the worker
  const worker = useRef(null);

  // We use the useEffect hook to set up the worker as soon as the component mounts.
  useEffect(() => {
    if (!worker.current) {
      // Create the worker if it does not yet exist.
      worker.current = new Worker(new URL('./worker.js', import.meta.url), {
        type: 'module'
      });
    }

    // Create a callback function for messages from the worker thread.
    const onMessageReceived = (e) => {
      switch (e.data.status) {
        case 'initiate':
          setReady(false);
          break;
        case 'progress':
          setProgress(e.data.progress);
          break;
        case 'done':
          setReady(true);
          break;
        case 'ready':
          setReady(true);
          break;
        case 'complete':
          setResult(e.data.output[0]);
          setDisabled(false);
          break;
      }
    };

    // Attach the callback function as an event listener.
    worker.current.addEventListener('message', onMessageReceived);

    // Define a cleanup function for when the component unmounts.
    return () => worker.current.removeEventListener('message', onMessageReceived);
  }, []);

  const classify = useCallback(() => {
    setDisabled(true);
    worker.current.postMessage({ text: input });
  }, [input]);

  return (
    <div className="App">
      <h1>React + AI (Client-side)</h1>
      <p>This app uses <a href="https://huggingface.co/docs/transformers.js" target="_blank">Transformers.js</a> to run AI models directly in your browser!</p>

      <div className="container">
        <textarea 
          value={input} 
          rows={4}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Enter text to analyze sentiment..."
        />
        
        <button disabled={disabled || ready === false} onClick={classify}>
          {ready === false ? 'Loading model...' : 'Analyze Sentiment'}
        </button>

        {ready === false && (
          <div className="progress-bar-container">
            <div className="progress-bar" style={{ width: `${progress}%` }}></div>
            <p className="status">Loading model: {Math.round(progress)}%</p>
          </div>
        )}

        {result && (
          <div className="result">
            <h3>Result:</h3>
            <p>
              Label: <span className={result.label.toLowerCase()}>{result.label}</span>
            </p>
            <p>
              Confidence: <strong>{(result.score * 100).toFixed(2)}%</strong>
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
