
import { useState, useEffect } from "react";
import "./App.css";

import {
  Link,
  Routes,
  Route,
  useNavigate
} from "react-router-dom";

import Login from "./pages/Login";
import Register from "./pages/Register";

const API_URL = "http://127.0.0.1:8000/api";

function Home() {
  return (
    <div className="home-container">
      <h1>ResolveIT</h1>
      <h2>IT Service Management Platform</h2>

      <p>Manage and track your IT support requests.</p>

      <Link to="/login">Login</Link>
      {" | "}
      <Link to="/register">Register</Link>
    </div>
  );
}

function Dashboard() {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const token = localStorage.getItem("access");

  useEffect(() => {
    if (!token) {
      navigate("/login");
      return;
    }

    const fetchDashboard = async () => {
      try {
        const headers = {
          Authorization: `Bearer ${token}`
        };

        const [userResponse, ticketResponse] = await Promise.all([
          fetch(`${API_URL}/users/me/`, { headers }),
          fetch(`${API_URL}/tickets/`, { headers })
        ]);

        if (
          userResponse.status === 401 ||
          ticketResponse.status === 401
        ) {
          localStorage.removeItem("access");
          localStorage.removeItem("refresh");
          navigate("/login");
          return;
        }

        if (!userResponse.ok || !ticketResponse.ok) {
          throw new Error("Unable to load dashboard data.");
        }

        const userData = await userResponse.json();
        const ticketData = await ticketResponse.json();

        setUser(userData);

        setTickets(
          Array.isArray(ticketData)
            ? ticketData
            : ticketData.results || []
        );

      } catch (err) {
        setError(err.message || "Something went wrong.");
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, [token, navigate]);

  const handleLogout = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    navigate("/login");
  };

  const handleStatusUpdate = async (ticketId, newStatus) => {
    try {
      const response = await fetch(
        `${API_URL}/tickets/${ticketId}/status/`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`
          },
          body: JSON.stringify({
            status: newStatus
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || data.detail || "Status update failed."
        );
      }

      setTickets((previousTickets) =>
        previousTickets.map((ticket) =>
          ticket.id === ticketId
            ? { ...ticket, status: newStatus }
            : ticket
        )
      );

      alert("Ticket status updated successfully!");

    } catch (err) {
      alert(err.message);
    }
  };

  if (loading) {
    return <h2>Loading dashboard...</h2>;
  }

  if (error) {
    return <p style={{ color: "red" }}>{error}</p>;
  }

  if (!user) {
    return null;
  }

  const totalTickets = tickets.length;

  const openTickets = tickets.filter(
    (ticket) => ticket.status === "OPEN"
  ).length;

  const inProgressTickets = tickets.filter(
    (ticket) => ticket.status === "IN_PROGRESS"
  ).length;

  const resolvedTickets = tickets.filter(
    (ticket) => ticket.status === "RESOLVED"
  ).length;

  const canCreateTicket =
    user.role === "EMPLOYEE" || user.role === "ADMIN";

  const canUpdateStatus =
    user.role === "ENGINEER" || user.role === "ADMIN";

  return (
    <div className="dashboard-container">

      <header>
        <div>
          <h1>ResolveIT</h1>
          <p>IT Service Management Dashboard</p>
        </div>

        <button onClick={handleLogout}>
          Logout
        </button>
      </header>

      <section className="welcome-section">
        <h2>Welcome, {user.username}!</h2>
        <p>Role: {user.role}</p>
        <p>Manage and monitor your IT support requests.</p>
      </section>

      <section className="stats-container">

        <div className="stat-card">
          <h3>Total Tickets</h3>
          <h2>{totalTickets}</h2>
        </div>

        <div className="stat-card">
          <h3>Open Tickets</h3>
          <h2>{openTickets}</h2>
        </div>

        <div className="stat-card">
          <h3>In Progress</h3>
          <h2>{inProgressTickets}</h2>
        </div>

        <div className="stat-card">
          <h3>Resolved</h3>
          <h2>{resolvedTickets}</h2>
        </div>

      </section>

      <section className="tickets-section">

        <div className="tickets-heading">
          <h2>Recent Tickets</h2>

          {canCreateTicket && (
            <button onClick={() => navigate("/tickets/new")}>
              + Create Ticket
            </button>
          )}
        </div>

        {tickets.length === 0 ? (
          <p>No tickets found.</p>
        ) : (
          tickets.map((ticket) => (
            <div className="ticket-card" key={ticket.id}>

              <h3>{ticket.title}</h3>

              <p>Ticket ID: {ticket.id}</p>
              <p>Category: {ticket.category}</p>
              <p>Priority: {ticket.priority}</p>
              <p>Status: {ticket.status}</p>

              {canUpdateStatus && (
                <div>
                  <label>
                    Update Status:
                  </label>

                  <select
                    value={ticket.status}
                    onChange={(e) =>
                      handleStatusUpdate(
                        ticket.id,
                        e.target.value
                      )
                    }
                  >
                    <option value="OPEN">Open</option>
                    <option value="IN_PROGRESS">In Progress</option>
                    <option value="RESOLVED">Resolved</option>
                    <option value="CLOSED">Closed</option>
                  </select>
                </div>
              )}

            </div>
          ))
        )}

      </section>

    </div>
  );
}

function CreateTicket() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    title: "",
    description: "",
    category: "HARDWARE",
    priority: "MEDIUM"
  });

  const [error, setError] = useState("");

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const token = localStorage.getItem("access");

    if (!token) {
      navigate("/login");
      return;
    }

    try {
      const response = await fetch(`${API_URL}/tickets/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify(formData)
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || data.error || JSON.stringify(data)
        );
      }

      alert("Ticket created successfully!");
      navigate("/dashboard");

    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="create-ticket-container">

      <h1>Create Support Ticket</h1>

      <form onSubmit={handleSubmit}>

        <div>
          <label>Ticket Title</label>
          <input
            type="text"
            name="title"
            value={formData.title}
            onChange={handleChange}
            required
          />
        </div>

        <div>
          <label>Description</label>
          <textarea
            name="description"
            value={formData.description}
            onChange={handleChange}
            required
          />
        </div>

        <div>
          <label>Category</label>
          <select
            name="category"
            value={formData.category}
            onChange={handleChange}
          >
            <option value="HARDWARE">Hardware</option>
            <option value="SOFTWARE">Software</option>
            <option value="NETWORK">Network</option>
            <option value="EMAIL">Email</option>
            <option value="ACCESS">Access</option>
            <option value="OTHER">Other</option>
          </select>
        </div>

        <div>
          <label>Priority</label>
          <select
            name="priority"
            value={formData.priority}
            onChange={handleChange}
          >
            <option value="LOW">Low</option>
            <option value="MEDIUM">Medium</option>
            <option value="HIGH">High</option>
            <option value="CRITICAL">Critical</option>
          </select>
        </div>

        {error && (
          <p style={{ color: "red" }}>{error}</p>
        )}

        <button type="submit">
          Submit Ticket
        </button>

      </form>

      <button onClick={() => navigate("/dashboard")}>
        Back to Dashboard
      </button>

    </div>
  );
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/tickets/new" element={<CreateTicket />} />
    </Routes>
  );
}

export default App;
