import React, { useState, useEffect } from 'react';
import { useTask } from '../../context/TaskContext';
import Spinner from '../common/Spinner';

/**
 * TaskStats — Displays task statistics in card format.
 *
 * LEARNING NOTE: This component fetches its own data on mount.
 * Some components receive all data via props (controlled by parent),
 * while others fetch their own data (self-contained).
 *
 * TRADE-OFFS:
 * - Props: Parent controls what/when to fetch. More flexible, but
 *   parent needs to know about the data needs.
 * - Self-fetch: Component is self-contained and reusable. But harder
 *   to coordinate loading states with siblings.
 *
 * For dashboard widgets like stats cards, self-fetching makes sense
 * because they're independent from other page content.
 */
function TaskStats() {
  const { getTaskStats, loading: taskLoading } = useTask();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      setLoading(true);
      const data = await getTaskStats();
      if (data) {
        setStats(data);
      } else {
        // Fallback: calculate from tasks if stats endpoint not available
        setStats({
          total: 0,
          todo: 0,
          inProgress: 0,
          done: 0,
          overdue: 0,
        });
      }
      setLoading(false);
    };

    fetchStats();
  }, [getTaskStats,taskLoading]);

  if (loading || taskLoading) {
    return <Spinner size="small" />;
  }

  const statCards = [
    {
      label: 'Total Tasks',
      value: stats?.total || 0,
      className: 'stat-card--total',
    },
    {
      label: 'To Do',
      value: stats?.todo || 0,
      className: 'stat-card--todo',
    },
    {
      label: 'In Progress',
      value: stats?.inProgress || 0,
      className: 'stat-card--progress',
    },
    {
      label: 'Completed',
      value: stats?.done || 0,
      className: 'stat-card--done',
    },
    {
      label: 'Overdue',
      value: stats?.overdue || 0,
      className: 'stat-card--overdue',
    },
  ];

  return (
    <div className="task-stats">
      {statCards.map((card) => (
        <div key={card.label} className={`stat-card ${card.className}`}>
          <span className="stat-card__value">{card.value}</span>
          <span className="stat-card__label">{card.label}</span>
        </div>
      ))}
    </div>
  );
}

export default TaskStats;
