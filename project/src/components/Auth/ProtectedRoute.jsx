import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const ProtectedRoute = ({ children, allowedRoles, requiredRole }) => {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 via-blue-50 to-green-100 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-500"></div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  const rolesToCheck = allowedRoles && allowedRoles.length > 0
    ? allowedRoles
    : requiredRole
      ? [requiredRole]
      : [];

  if (rolesToCheck.length > 0) {
    const userRole = user.role?.toLowerCase();
    const allowedRolesLower = rolesToCheck
      .map((role) => (typeof role === 'string' ? role.toLowerCase() : ''))
      .filter(Boolean);

    if (!userRole || !allowedRolesLower.includes(userRole)) {
      const defaultRoute = userRole === 'farmer' ? '/farmer-dashboard' : '/labour-dashboard';
      return <Navigate to={defaultRoute} replace />;
    }
  }

  return children;
};

export default ProtectedRoute;
