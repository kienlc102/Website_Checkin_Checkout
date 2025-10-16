import react from "react";
import "../styles/globalStyle.css";
import { NavLink } from "react-router-dom";
import { useState, useEffect } from "react";
import VideoStream from "../components/VideoStream";

const Header = () => {
    return (
        <div style={{background: "linear-gradient(135deg, #ff512f 30%, #dd2476 90%)"}}>
            <nav className="navbar navbar-expand-lg navbar-dark navbar-custom fixed-top">
                <div className="container px-5">
                    <a className="navbar-brand" href="#page-top">Face recognition project</a>
                    <button className="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarResponsive" aria-controls="navbarResponsive" aria-expanded="false" aria-label="Toggle navigation"><span className="navbar-toggler-icon"></span></button>
                    <div className="collapse navbar-collapse" id="navbarResponsive">
                        <ul className="navbar-nav ms-auto">
                            <li className="nav-item"><NavLink className="nav-link" to="/">Home</NavLink></li>
                            <li className="nav-item"><NavLink className="nav-link" >Check-in</NavLink></li>
                            <li className="nav-item"><NavLink className="nav-link" >Check-out</NavLink></li>
                            <li className="nav-item"><NavLink className="nav-link" >Add more student</NavLink></li>
                        </ul>
                    </div>
                </div>
            </nav>
            <br/>
            <br/>
            <br/>
            <VideoStream />
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
            <br/>
        </div>
    );
};
export default Header;