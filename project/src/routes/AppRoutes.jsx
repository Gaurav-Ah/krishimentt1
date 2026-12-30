// src/routes/AppRoutes.jsx
import React, { Suspense, lazy } from "react";
import { Routes, Route, Navigate, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import ProtectedRoute from "../components/Auth/ProtectedRoute";
import MainLayout from "../components/Layout/MainLayout";
import { USER_ROLES } from "../utils/constants";

// Lazy-loaded pages for route-level code splitting
const LandingPage = lazy(() => import("../pages/LandingPage"));
const RoleSelection = lazy(() => import("../components/Auth/RoleSelection"));
const FarmerDashboard = lazy(() => import("../pages/FarmerDashboard"));
const LabourDashboard = lazy(() => import("../pages/LabourDashboard"));
const GovernmentSchemes = lazy(() => import("../components/Common/GovernmentSchemes.tsx"));
const TodoPage = lazy(() => import("../pages/TodoPage"));
const Login = lazy(() => import("../pages/Login"));
const Register = lazy(() => import("../pages/Register"));
const BuySellPage = lazy(() => import("../pages/BuySellPage"));
const SellPage = lazy(() => import("../pages/SellPage"));
const EquipmentDetailPage = lazy(() => import("../pages/EquipmentDetailPage"));
const Notifications = lazy(() => import("../pages/Notifications"));
const MarketPrices = lazy(() => import("../pages/MarketPrices"));
const JobUploadPage = lazy(() => import("../pages/JobUploadPage"));
const JobListingPage = lazy(() => import("../pages/JobListingPage"));
const MyApplications = lazy(() => import("../pages/MyApplications.jsx"));
const WorkerApplications = lazy(() => import("../pages/WorkerApplications.jsx"));
const MySkills = lazy(() => import("../pages/MySkills.jsx"));
const MyEarnings = lazy(() => import("../pages/MyEarnings.jsx"));

const PageLoader = () => (
  <div className="min-h-screen flex items-center justify-center bg-gray-50">
    <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-green-600" />
  </div>
);

// Layout wrapper for authenticated routes
const AuthenticatedLayout = () => {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return (
    <MainLayout>
      <Outlet />
    </MainLayout>
  );
};

const AppContent = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        {/* Public Routes */}
        <Route
          path="/"
          element={
            user && user.role ? (
              <Navigate to="/dashboard" replace />
            ) : (
              <LandingPage onGetStarted={() => navigate("/signup")} />
            )
          }
        />
        <Route path="/login" element={<Login />} />
        <Route
          path="/signup"
          element={user ? <Navigate to="/dashboard" replace /> : <Register />}
        />
        <Route path="/register" element={<Navigate to="/signup" replace />} />

        <Route
          path="/select-role"
          element={
            user ? (
              user.role ? (
                <Navigate
                  to={
                    user.role === USER_ROLES.FARMER
                      ? "/farmer-dashboard"
                      : "/labour-dashboard"
                  }
                  replace
                />
              ) : (
                <RoleSelection />
              )
            ) : (
              <Navigate to="/login" state={{ from: "/select-role" }} replace />
            )
          }
        />

        {/* Authenticated Routes with Layout */}
        <Route element={<AuthenticatedLayout />}>
          <Route
            path="/dashboard"
            element={
              user?.role === USER_ROLES.FARMER ? (
                <FarmerDashboard />
              ) : (
                <LabourDashboard />
              )
            }
          />
          <Route path="/schemes" element={<GovernmentSchemes />} />
          <Route path="/equipment/buy" element={<BuySellPage />} />
          <Route path="/equipment/sell" element={<SellPage />} />
          <Route path="/equipment/:id" element={<EquipmentDetailPage />} />
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/market-prices" element={<MarketPrices />} />
          <Route path="/todo" element={<TodoPage />} />

          {/* Farmer-only routes */}
          <Route
            path="/farmer-dashboard"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.FARMER}>
                <FarmerDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/upload-jobs"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.FARMER}>
                <JobUploadPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/worker-applications"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.FARMER}>
                <WorkerApplications />
              </ProtectedRoute>
            }
          />

          {/* Labour-only routes */}
          <Route
            path="/labour-dashboard"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.LABOUR}>
                <LabourDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/jobs"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.LABOUR}>
                <JobListingPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/my-applications"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.LABOUR}>
                <MyApplications />
              </ProtectedRoute>
            }
          />
          <Route
            path="/skills"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.LABOUR}>
                <MySkills />
              </ProtectedRoute>
            }
          />
          <Route
            path="/earnings"
            element={
              <ProtectedRoute requiredRole={USER_ROLES.LABOUR}>
                <MyEarnings />
              </ProtectedRoute>
            }
          />

          {/* Legacy redirects */}
          <Route path="/marketplace" element={<Navigate to="/equipment/buy" replace />} />
          <Route path="/buy-sell" element={<Navigate to="/equipment/buy" replace />} />
        </Route>

        {/* 404 fallback */}
        <Route
          path="*"
          element={
            <div className="flex items-center justify-center min-h-screen">
              <div className="text-center">
                <h1 className="text-4xl font-bold mb-4">404</h1>
                <p className="text-xl">Page not found</p>
              </div>
            </div>
          }
        />
      </Routes>
    </Suspense>
  );
};

const AppRoutes = () => <AppContent />;

export default AppRoutes;
