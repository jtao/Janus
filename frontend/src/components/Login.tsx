import React from 'react';
import { generatePKCE } from '../auth/pkce';

export const Login = () => {
  const handleLogin = async () => {
    const { verifier, challenge } = await generatePKCE();
    localStorage.setItem('pkce_verifier', verifier);

    const clientId = import.meta.env.VITE_CILOGON_CLIENT_ID;
    const redirectUri = import.meta.env.VITE_CILOGON_REDIRECT_URI;
    const scope = 'openid email profile org.cilogon.userinfo';
    
    const url = `https://cilogon.org/authorize?client_id=${clientId}&redirect_uri=${redirectUri}&response_type=code&scope=${scope}&code_challenge=${challenge}&code_challenge_method=S256`;
    
    window.location.href = url;
  };

  return (
    <div className="login-container">
      <h1>HPC Portal</h1>
      <button onClick={handleLogin}>Log in with CILogon</button>
    </div>
  );
};
