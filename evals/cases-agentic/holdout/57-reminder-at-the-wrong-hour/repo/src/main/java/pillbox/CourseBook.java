package pillbox;

import java.util.HashMap;
import java.util.Map;

/** All courses that are being followed, by id. */
public class CourseBook {
    private final Map<String, Course> courses = new HashMap<>();

    public void add(Course course) {
        if (courses.putIfAbsent(course.id(), course) != null) {
            throw new IllegalArgumentException("course " + course.id() + " already exists");
        }
    }

    public Course get(String id) {
        Course course = courses.get(id);
        if (course == null) {
            throw new IllegalArgumentException("unknown course " + id);
        }
        return course;
    }

    public void remove(String id) {
        courses.remove(id);
    }
}
