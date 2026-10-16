import React, { Component } from "react";
import type { ErrorInfo, ReactNode } from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

// Error boundary to prevent blank screen on error
interface EBProps { children: ReactNode }
interface EBState { hasError: boolean, error: string }
class ErrorBoundary extends Component<EBProps, EBState> {
  constructor(props: EBProps) {
    super(props);
    this.state = { hasError: false, error: "" };
  }
  static getDerivedStateFromError(error: Error): EBState {
    return { hasError: true, error: error.message };
  }
  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("App crashed:", error, info.componentStack);
  }
  render() {
    if (this.state.hasError) {
      return React.createElement("div", {
        style: {
          padding: "40px", textAlign: "center", fontFamily: "sans-serif",
          color: "#666", marginTop: "80px"
        }
      }, [
        React.createElement("h2", { key: "h", style: {color: "#e74c3c"} }, "???????"),
        React.createElement("p", { key: "p" }, "?????????"),
        React.createElement("button", {
          key: "b",
          onClick: () => { this.setState({ hasError: false, error: "" }); window.location.reload(); },
          style: { padding: "8px 24px", marginTop: "16px", cursor: "pointer", background: "#3498db", color: "#fff", border: "none", borderRadius: "4px" }
        }, "????"),
      ]);
    }
    return this.props.children;
  }
}

// Global styles
document.documentElement.style.margin = "0";
document.documentElement.style.padding = "0";
document.body.style.margin = "0";
document.body.style.padding = "0";
document.body.style.fontFamily = "'Segoe UI', system-ui, -apple-system, sans-serif";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <App />
    </ErrorBoundary>
  </React.StrictMode>
);
