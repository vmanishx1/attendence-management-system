import axios from "axios";

const API = axios.create({
  baseURL: process.env.REACT_APP_API_URL || "https://attendance-backend-manish.onrender.com/api"
});

export default API;