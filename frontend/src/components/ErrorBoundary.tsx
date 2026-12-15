import React from 'react';

interface ErrorBoundaryState {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<
  { children: React.ReactNode },
  ErrorBoundaryState
> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, message: '' };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, message: error.message || 'Unexpected UI error' };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="p-6 rounded-lg border border-red-500/30 bg-red-950/20 text-red-200">
          <h2 className="text-lg font-semibold">Something went wrong</h2>
          <p className="text-sm mt-1 opacity-80">{this.state.message}</p>
        </div>
      );
    }
    return this.props.children;
  }
}
