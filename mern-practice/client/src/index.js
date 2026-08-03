import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import './index.css';
import App from './App';

/**
 * LEARNING NOTE: BrowserRouter wraps the entire app at the top level.
 * This provides routing context to ALL components below it.
 * We place it here (not in App.js) so that App.js can use useNavigate
 * and other router hooks directly.
 *
 * React.StrictMode renders components twice in development to help
 * catch side effects. It does NOT affect production builds.
 */
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </React.StrictMode>
);
