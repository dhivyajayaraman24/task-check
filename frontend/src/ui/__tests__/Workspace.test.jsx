import '@testing-library/jest-dom';
import { fireEvent, render, screen } from '@testing-library/react';

import { Workspace, resolveWorkspace } from '../Workspace.jsx';

const sessions = {
  member: {
    subject: 'member-ash-rivera',
    roles: ['member'],
    branch_ids: ['br-north-loop'],
  },
  staff: {
    subject: 'staff-jordan-lee',
    roles: ['front_desk', 'trainer'],
    branch_ids: ['br-north-loop'],
  },
  manager: {
    subject: 'manager-morgan-chen',
    roles: ['branch_manager', 'ops'],
    branch_ids: ['br-north-loop', 'br-west-market'],
  },
};

test('TASK-002 AC-002 maps synthetic sessions to member staff and manager shells', () => {
  /**
   * feature_id: REQ-002
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Synthetic member, staff, and manager identities land in matching shells.
   */
  expect(resolveWorkspace(sessions.member)).toMatchObject({
    key: 'member',
    route: '/member',
    title: 'Member app',
  });
  expect(resolveWorkspace(sessions.staff)).toMatchObject({
    key: 'staff',
    route: '/staff',
    title: 'Staff console',
  });
  expect(resolveWorkspace(sessions.manager)).toMatchObject({
    key: 'portal',
    route: '/portal',
    title: 'Manager portal',
  });
});

test('TASK-002 AC-002 renders workspace shell from server-derived session roles', () => {
  /**
   * feature_id: REQ-002
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: The visible shell reflects roles returned by the API session.
   */
  render(
    <Workspace
      appState={{ status: 'signed-in' }}
      onSignOut={() => undefined}
      session={sessions.manager}
    />,
  );

  expect(screen.getByRole('heading', { level: 1, name: 'Manager portal' })).toBeInTheDocument();
  expect(screen.getByRole('navigation', { name: /manager portal navigation/i })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Audit log' })).toBeInTheDocument();
  expect(screen.getByRole('status')).toHaveTextContent('Signed in');
});

test('TASK-002 AC-002 preserves manager shell controls by role and label', () => {
  /**
   * feature_id: REQ-002
   * run_id: 3c91fd5b2b7a40c3bdab29db554e793b
   * task_id: TASK-002
   * acceptance: AC-002
   * verifies: Manager navigation and account dialog remain accessible through user-facing controls.
   */
  render(
    <Workspace
      appState={{ status: 'signed-in' }}
      onSignOut={() => undefined}
      session={sessions.manager}
    />,
  );

  fireEvent.click(screen.getByRole('button', { name: 'Audit log' }));
  expect(screen.getByRole('heading', { level: 2, name: 'Audit log' })).toBeInTheDocument();

  fireEvent.click(screen.getByRole('button', { name: 'Account' }));
  expect(screen.getByRole('dialog', { name: 'Workspace access' })).toBeInTheDocument();
  expect(screen.getByText('manager-morgan-chen')).toBeInTheDocument();

  fireEvent.click(screen.getByRole('button', { name: 'Close' }));
  expect(screen.queryByRole('dialog', { name: 'Workspace access' })).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Account' })).toHaveFocus();
});
