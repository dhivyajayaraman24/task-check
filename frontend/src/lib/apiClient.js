const jsonHeaders = {
  Accept: "application/json"
};

export const accountRoutes = {
  recovery: "/api/v1/auth/recovery",
  signIn: "/api/v1/auth/sign-in"
};

export async function getMe({ signal } = {}) {
  const response = await fetch("/api/v1/me", {
    headers: jsonHeaders,
    signal
  });

  if (!response.ok) {
    throw new Error("Account context is unavailable.");
  }

  return response.json();
}
