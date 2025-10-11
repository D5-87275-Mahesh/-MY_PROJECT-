import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';
import { ToggleThemeProvider } from '../src/Components/header/ThemeSwitcher';
// import reportWebVitals from './reportWebVitals';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <ToggleThemeProvider><App /></ToggleThemeProvider>
  </React.StrictMode>
);

