import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import InterviewSetup from "../pages/InterviewSetup";
import InterviewSession from "../pages/InterviewSession";
import InterviewReport from "../pages/InterviewReport";

const AppRoutes = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<InterviewSetup />} />
        <Route path="/session" element={<InterviewSession />} />
        <Route path="/report" element={<InterviewReport />} />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  );
};

export default AppRoutes;
