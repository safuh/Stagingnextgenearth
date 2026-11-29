"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiGet, apiPost, clearSession, getAuthenticationContext, restoreSession } from "@/lib/api";
import { ORGANIZATION_SLUG } from "@/lib/organization";
import { saveThenRefresh } from "@/lib/mutation-feedback";

type Course = {
  id: string;
  organization_id: string;
  title: string;
  slug: string;
  description: string;
  category: string | null;
  delivery_mode: string;
};
type Application = {
  id: string;
  course_id: string;
  course_title: string;
  revision_number: number | null;
  status: string;
  progress_percent: number;
};
type LearnerAttendance = {
  id: string;
  course_id: string;
  course_title: string;
  session_title: string;
  session_date: string;
  attendance_status: string;
};
type LearnerMentorship = {
  id: string;
  course_id: string;
  course_title: string;
  relationship: "mentor" | "mentee";
  status: string;
  notes: string | null;
  created_at: string;
};
type CurriculumPreview = {
  modules: Array<{
    id: string;
    title: string;
    description: string | null;
    lessons: Array<{
      id: string;
      title: string;
      content: string | null;
      resource_url: string | null;
      duration_minutes: number | null;
    }>;
  }>;
};

export default function LearnerPortalPage() {
  const [authenticated, setAuthenticated] = useState(false);
  const [courses, setCourses] = useState<Course[]>([]);
  const [curriculumPreviews, setCurriculumPreviews] = useState<Record<string, CurriculumPreview>>({});
  const [applications, setApplications] = useState<Application[]>([]);
  const [attendance, setAttendance] = useState<LearnerAttendance[]>([]);
  const [mentorships, setMentorships] = useState<LearnerMentorship[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function loadLearnerData() {
    const organization = await apiGet<{ id: string; name: string; slug: string }>(
      `/public/organizations/${ORGANIZATION_SLUG}`,
    );
    const [mine, attendanceRows, mentorshipRows] = await Promise.all([
      apiGet<Application[]>(`/organizations/${organization.id}/learning/my-enrollments`),
      apiGet<LearnerAttendance[]>(`/organizations/${organization.id}/learning/my-attendance`),
      apiGet<LearnerMentorship[]>(`/organizations/${organization.id}/learning/my-mentorships`),
    ]);
    setApplications(mine);
    setAttendance(attendanceRows);
    setMentorships(mentorshipRows);
  }

  useEffect(() => {
    let active = true;
    apiGet<Course[]>(`/public/organizations/${ORGANIZATION_SLUG}/courses`)
      .then(async (items) => {
        if (!active) return;
        setCourses(items);
        const previews = await Promise.all(items.map(async (course) => {
          try {
            const outline = await apiGet<CurriculumPreview>(
              `/public/organizations/${ORGANIZATION_SLUG}/courses/${course.slug}/curriculum`,
            );
            return [course.slug, outline] as const;
          } catch {
            return [course.slug, null] as const;
          }
        }));
        if (active) setCurriculumPreviews(Object.fromEntries(
          previews.filter((entry): entry is readonly [string, CurriculumPreview] => entry[1] !== null),
        ));
      })
      .catch((cause: unknown) => {
        if (active) setError(cause instanceof Error ? cause.message : "Unable to load published courses.");
      });
    restoreSession().then(async (session) => {
      if (!active || !session) return;
      try {
        const context = await getAuthenticationContext();
        const hasLearnerAccess = context.memberships.some(
          (membership) => membership.status === "active" && membership.roles.includes("learner"),
        );
        if (!hasLearnerAccess) {
          if (active) setError("This account does not have learner access. Use the staff or partner portal, or ask an administrator for a learner invitation.");
          return;
        }
        if (active) setAuthenticated(true);
        await loadLearnerData();
      } catch (cause) {
        if (active) setError(cause instanceof Error ? cause.message : "Unable to load learner data.");
      }
    }).catch(() => undefined);
    return () => { active = false; };
  }, []);

  async function apply(course: Course) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const outcome = await saveThenRefresh(
        () => apiPost<{ id: string; status: string }>(
          `/organizations/${course.organization_id}/learning/courses/${course.id}/enrollments`,
          {},
        ),
        (result) => setNotice(`Application submitted for ${course.title}. Status: ${result.status}.`),
        loadLearnerData,
      );
      if (!outcome.refreshed) {
        setError("Your course application was saved, but the learner dashboard could not refresh. Reload this page to see the latest application status.");
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to submit your application.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="workspace-shell">
      <header className="workspace-topbar">
        <Link className="brand" href="/">NextGen For Earth</Link>
        <nav className="learner-top-nav" aria-label="Learner navigation">
          <Link className="secondary-action" href="/">Public website</Link>
          {authenticated ? <Link className="secondary-action" href="/account/security">Account security</Link> : null}
          {authenticated ? <button className="workspace-signout" type="button" onClick={() => { clearSession(); window.location.assign("/learners"); }}>Sign out</button> : <Link className="secondary-action" href="/learners/sign-in">Learner sign in</Link>}
        </nav>
      </header>
      <section className="workspace-content">
        <p className="eyebrow">LEARNING COMMUNITY</p>
        <h1 className="workspace-title">Learn. Apply.<br /><em>Make a difference.</em></h1>
        <p className="workspace-muted">Explore published climate learning pathways. Learner accounts are issued through role-specific invitations from an authorised programme team; course access follows the enrolment and role assigned to your invitation.</p>
        {error && <p className="workspace-error" role="alert">{error}</p>}
        {notice && <p className="workspace-notice" role="status">{notice}</p>}

        {!authenticated ? (
          <>
          <section className="staff-card">
            <h2>Explore published courses</h2>
            {courses.length === 0 ? (
              <p className="workspace-muted">No courses are currently published. New learning opportunities will appear here when programme teams release them.</p>
            ) : (
              <div className="portal-grid">
                {courses.map((course) => (
                  <article className="portal-card" key={course.id}>
                    <p className="portal-tag">{course.category || "Learning"} · {course.delivery_mode.replaceAll("_", " ")}</p>
                    <h3>{course.title}</h3>
                    <p className="portal-description">{course.description}</p>
                    {curriculumPreviews[course.slug] && (
                      <details className="public-curriculum-preview">
                        <summary>
                          Explore curriculum · {curriculumPreviews[course.slug].modules.length} modules · {curriculumPreviews[course.slug].modules.reduce((count, module) => count + module.lessons.length, 0)} lessons
                        </summary>
                        {curriculumPreviews[course.slug].modules.map((module, moduleIndex) => (
                          <details key={module.id} className="public-curriculum-module">
                            <summary>Module {String(moduleIndex + 1).padStart(2, "0")} · {module.title} ({module.lessons.length} lessons)</summary>
                            {module.description && <p className="workspace-muted">{module.description}</p>}
                            {module.lessons.map((lesson, lessonIndex) => (
                              <article key={lesson.id} className="public-curriculum-lesson">
                                <p className="portal-tag">LESSON {String(lessonIndex + 1).padStart(2, "0")}{lesson.duration_minutes ? ` · ${lesson.duration_minutes} min` : ""}</p>
                                <h4>{lesson.title}</h4>
                                {lesson.content && <p className="learner-lesson-content">{lesson.content}</p>}
                                {lesson.resource_url && <a href={lesson.resource_url} target="_blank" rel="noreferrer">Further reading / source</a>}
                              </article>
                            ))}
                          </details>
                        ))}
                      </details>
                    )}
                    <Link className="primary-action" href="/learners/sign-in">Sign in to continue</Link>
                  </article>
                ))}
              </div>
            )}
          </section>
          <section className="staff-card learner-access-card">
            <p className="eyebrow">LEARNER ACCESS</p>
            <h2>Continue your learning journey</h2>
            <p className="workspace-muted">Learner accounts are created through secure, role-specific invitations from an authorised programme team. Existing learners can sign in to their classroom.</p>
            <Link className="primary-action" href="/learners/sign-in">Open learner sign in</Link>
          </section>
          </>
        ) : (
          <>
            <section className="workspace-stats learner-stats" aria-label="Learning summary">
              <article><span>APPLICATIONS</span><strong>{applications.length}</strong><p>All course applications</p></article>
              <article><span>AWAITING REVIEW</span><strong>{applications.filter((item) => ["submitted", "pending", "under_review"].includes(item.status)).length}</strong><p>Applications not yet decided</p></article>
              <article><span>APPROVED / ACTIVE</span><strong>{applications.filter((item) => ["approved", "in_progress"].includes(item.status)).length}</strong><p>Courses available to start or continue</p></article>
              <article><span>COMPLETED</span><strong>{applications.filter((item) => item.status === "completed").length}</strong><p>Completed course enrolments</p></article>
            </section>
            <section className="staff-card">
              <h2>Published learning opportunities</h2>
              {courses.length === 0 ? <p className="workspace-muted">No published courses are currently accepting applications.</p> : (
                <div className="portal-grid">
                  {courses.map((course) => {
                    const application = applications.find((item) => item.course_id === course.id);
                    return (
                      <article className="portal-card" key={course.id}>
                        <p className="portal-tag">{course.category || "Learning"} · {course.delivery_mode.replaceAll("_", " ")}</p>
                        <h3>{course.title}</h3>
                        <p className="portal-description">{course.description}</p>
                        {curriculumPreviews[course.slug] && (
                          <details className="public-curriculum-preview">
                            <summary>
                              Explore curriculum · {curriculumPreviews[course.slug].modules.length} modules · {curriculumPreviews[course.slug].modules.reduce((count, module) => count + module.lessons.length, 0)} lessons
                            </summary>
                            {curriculumPreviews[course.slug].modules.map((module, moduleIndex) => (
                              <details key={module.id} className="public-curriculum-module">
                                <summary>Module {String(moduleIndex + 1).padStart(2, "0")} · {module.title} ({module.lessons.length} lessons)</summary>
                                {module.description && <p className="workspace-muted">{module.description}</p>}
                                {module.lessons.map((lesson, lessonIndex) => (
                                  <article key={lesson.id} className="public-curriculum-lesson">
                                    <p className="portal-tag">LESSON {String(lessonIndex + 1).padStart(2, "0")}{lesson.duration_minutes ? ` · ${lesson.duration_minutes} min` : ""}</p>
                                    <h4>{lesson.title}</h4>
                                    {lesson.content && <p className="learner-lesson-content">{lesson.content}</p>}
                                    {lesson.resource_url && <a href={lesson.resource_url} target="_blank" rel="noreferrer">Further reading / source</a>}
                                  </article>
                                ))}
                              </details>
                            ))}
                          </details>
                        )}
                        {application ? (
                          <>
                            <p className="workspace-muted">Application: {application.status.replaceAll("_", " ")} · Progress {application.progress_percent}%</p>
                            {application.revision_number !== null && <p className="workspace-muted">Enrolled curriculum revision {application.revision_number}</p>}
                            {["approved", "in_progress", "completed"].includes(application.status) && (
                              <Link className="primary-action" href={`/learners/courses/${course.id}`}>Open classroom</Link>
                            )}
                          </>
                        ) : (
                          <button className="primary-action" disabled={busy} onClick={() => void apply(course)}>Apply for this course</button>
                        )}
                      </article>
                    );
                  })}
                </div>
              )}
            </section>
            <section className="staff-card">
              <h2>Your applications</h2>
              {applications.length === 0 ? <p className="workspace-muted">You have not applied to a course yet.</p> : applications.map((application) => (
                <p key={application.id}>{application.course_title} — {application.status.replaceAll("_", " ")} ({application.progress_percent}% complete){application.revision_number !== null ? ` · Curriculum revision ${application.revision_number}` : ""}</p>
              ))}
            </section>
            <section className="learner-history-grid" aria-label="Your learning support and attendance">
              <article className="staff-card">
                <p className="eyebrow">LEARNING SUPPORT</p>
                <h2>Mentorship</h2>
                {mentorships.length === 0 ? (
                  <p className="workspace-muted">No mentorship relationship has been assigned to your learner account yet.</p>
                ) : mentorships.map((item) => (
                  <div className="learner-history-item" key={item.id}>
                    <strong>{item.course_title}</strong>
                    <p className="workspace-muted">{item.relationship === "mentee" ? "You are receiving mentorship" : "You are listed as a mentor"} · {item.status.replaceAll("_", " ")}</p>
                    <small>Added {new Date(item.created_at).toLocaleDateString()}</small>
                  </div>
                ))}
              </article>
              <article className="staff-card">
                <p className="eyebrow">PARTICIPATION RECORD</p>
                <h2>Attendance</h2>
                {attendance.length === 0 ? (
                  <p className="workspace-muted">No attendance has been recorded for your courses yet.</p>
                ) : attendance.slice(0, 12).map((item) => (
                  <div className="learner-history-item" key={item.id}>
                    <strong>{item.session_title}</strong>
                    <p className="workspace-muted">{item.course_title} · {item.attendance_status.replaceAll("_", " ")}</p>
                    <small>{new Date(item.session_date).toLocaleString()}</small>
                  </div>
                ))}
                {attendance.length > 12 && <p className="workspace-muted">Showing the 12 most recent records of {attendance.length}.</p>}
              </article>
            </section>
          </>
        )}
        <p><Link href="/">Return to the public website</Link></p>
      </section>
    </main>
  );
}
