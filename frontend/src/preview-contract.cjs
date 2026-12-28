const statusText = {
  idle: "Connecting",
  ok: "API ready",
  error: "API unavailable"
};

function getHealthState(responseOk, payload) {
  return responseOk && payload?.status === "ok" ? "ok" : "error";
}

function getHealthRequestOptions() {
  return {
    headers: {
      Accept: "application/json"
    }
  };
}

module.exports = {
  getHealthRequestOptions,
  getHealthState,
  statusText
};
