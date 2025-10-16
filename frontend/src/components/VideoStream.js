import React, { useState } from "react";
import axios from "axios";

const VideoStream = () => {
  const [visible, setVisible] = useState(false); // chỉ điều khiển hiển thị ảnh

  const startVideo = () => setVisible(true);
  const stopVideo = () => setVisible(false);

  const [name, setName] = useState("");
  const [response, setResponse] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault(); // tránh reload trang
    try {
      const res = await axios.post("http://localhost:8000/capture", { name });
      setResponse(res.data.status + " - " + res.data.name);
    } catch (err) {
      setResponse("Error: " + err.message);
    }
  };

  return (
    <div style={{ textAlign: "center", marginTop: "30px" }}>
      <h1>Face Recognition System</h1>
      <div style={{ marginBottom: "20px" }}>
        <button className="btn btn-outline-light flex-fill" onClick={startVideo}>Start</button>
        <button className="btn btn-outline-light flex-fill" onClick={stopVideo} style={{ marginLeft: "10px" }}>Stop</button>
      </div>
      {visible && (
        <img
          src="http://localhost:8000/video"
          alt="Face Stream"
          width="640"
          height="480"
          style={{ borderRadius: "8px", border: "2px solid #ccc" }}
        />
      )}
      <div style={{ textAlign: "center", marginTop: "50px" }}>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          value={name}
          placeholder="Enter name"
          onChange={(e) => setName(e.target.value)}
          required
        />
        <button className="btn btn-outline-light flex-fill" type="submit">Send Name</button>
      </form>
      {response && <p>{response}</p>}
    </div>
    </div>
  );
};

export default VideoStream;
