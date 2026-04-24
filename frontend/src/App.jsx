import React from "react";
import { InterviewProvider } from "./context/InterviewContext";
import AppRoutes from "./routes/AppRoutes";
import { Toaster } from "sonner";

function App() {
  return (
    <InterviewProvider>
      <AppRoutes />
      <Toaster
        position="top-right"
        richColors
        theme="light"
        toastOptions={{
          classNames: {
            toast: "bg-white shadow-lg rounded-lg",
            success: "bg-green-50 border border-green-200",
            error: "bg-red-50 border border-red-200",
            info: "bg-blue-50 border border-blue-200",
          },
        }}
      />
    </InterviewProvider>
  );
}

export default App;

