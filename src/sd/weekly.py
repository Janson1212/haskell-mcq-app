"""ECM2414 Software Development weekly practice (2026/27 slides, weeks 1-5 and 7-11).

Same format as the ECM2419 banks (see db/weekly_a.py): 4 options, `ans` = indices of the
correct ones (several allowed; weekly multi-answer prompts say "Select all that apply"),
every option has a why, `know` = card keys in sd/know.py, `src` = slides.
Questions marked "Jan 2023 Qn" / "Jan 2024 Qn" are past-paper questions whose key was worked
out from the slides (the papers were published without answers; only questions a slide
answers directly are used). `check` = a function run on every option (javacheck.py needs
--java; COV is plain Python).
"""
from .javacheck import JOUT, JCOMP, strip


def Q(**kw):
    kw.setdefault("check", None)
    kw.setdefault("code", "")
    return kw


SA = " Select all that apply."


def COV(t):
    """Slide's exampleMethod: if ((a >= 0) && (b > 0)). True if the calls take both edges."""
    calls = [tuple(int(x) for x in c.split(",")) for c in
             strip(t).replace("exampleMethod(", "").replace(")", "").replace(" and ", ";").split(";")]
    return {(a >= 0 and b > 0) for a, b in calls} == {True, False}


CAR = "class Car { static class Gearbox {} class Engine {} }\n"
START_RUN = """public class Main {
    public static void main(String[] args) throws Exception {
        Runnable task = () -> System.out.println(Thread.currentThread().getName());
        Thread t = new Thread(task);
        t.run();
        t.start();
        t.join();
    }
}"""
ATOMIC = """import java.util.concurrent.atomic.AtomicInteger;
public class Main {
    public static void main(String[] args) {
        AtomicInteger n = new AtomicInteger(10);
        int a = n.incrementAndGet();
        int b = n.getAndAdd(5);
        System.out.println(a + " " + b + " " + n.get());
    }
}"""
SINGLE = """class Logger {
    private static Logger instance;
    private Logger() {}
    public static Logger getInstance() {
        if (instance == null) instance = new Logger();
        return instance;
    }
}
public class Main {
    public static void main(String[] args) {
        System.out.println(Logger.getInstance() == Logger.getInstance());
    }
}"""
CONTAINER = "import java.util.*;\nclass Container<T> { private T contents; void add(T c) { contents = c; } T get() { return contents; } }\n"
MAPPUT = """import java.util.*;
public class Main {
    public static void main(String[] args) {
        Map<String, Integer> m = new HashMap<>();
        m.put("a", 1);
        m.put("a", 2);
        System.out.println(m.size() + " " + m.get("a"));
    }
}"""
FIELDS = """class Base { public int a; protected int b; }
class Sub extends Base { public int c; private int d; int e; }
public class Main {
    public static void main(String[] args) {
        System.out.println(Sub.class.getFields().length + " " + Sub.class.getDeclaredFields().length);
    }
}"""

SD_WEEKLY = [
# =============================== Week 1: SDLC, nested classes ===============================
Q(id="S1-01", topic="W1", name="waterfall", tags=["sdlc"],
  prompt="Which statements about the Waterfall approach are correct?" + SA,
  options=[("It breaks the software development life cycle into distinct sequential phases.", "Right: that is the definition on the slide."),
           ("It usually leads to very well-documented projects.", "Right: every phase is signed off, with its documents."),
           ("Errors propagate through if not spotted, which can be very expensive to fix.", "Right: the slide's main drawback."),
           ("Each phase doesn't have to be signed off before moving to the next.", "Wrong: each phase needs sign-off before the next starts.")],
  ans=[0, 1, 2], explain="Jan 2023 Q1. Sequential phases with sign-off give good documentation, but a missed error flows downstream.",
  know=["sd-sdlc"], src="SDLC s12"),

Q(id="S1-02", topic="W1", name="when waterfall", tags=["sdlc"],
  prompt="When should you consider using the waterfall methodology?" + SA,
  options=[("When the project is small.", "Right: official class-test answer."),
           ("When the product definition is stable.", "Right: little will change once a phase is signed off."),
           ("When the requirements are fixed and not ambiguous.", "Right: waterfall can't easily go back to requirements."),
           ("When the project is large.", "Wrong: large projects are where late-found errors become very expensive.")],
  ans=[0, 1, 2], explain="Class test 2026/27 Q1 (official answer B, C, D).",
  know=["sd-sdlc"], src="SDLC s12; class test Q1"),

Q(id="S1-03", topic="W1", name="RAD", tags=["sdlc"],
  prompt="Which statements about Rapid Application Development (RAD) are correct?" + SA,
  options=[("It focuses heavily on tool use to reduce development time and costs.", "Right: IDEs, GUI builders, database management systems."),
           ("The planning and software implementation are interleaved.", "Right: as on the slide."),
           ("It has no iteration, only sequential phases.", "Wrong: that describes waterfall; RAD iterates."),
           ("When iterations overrun, the deadline is extended so every requirement can be met.", "Wrong: RAD reduces requirements rather than extending the deadline.")],
  ans=[0, 1], explain="Jan 2024 Q3. In RAD the business need and the deadline come first.",
  know=["sd-sdlc"], src="SDLC s14"),

Q(id="S1-04", topic="W1", name="prototyping", tags=["sdlc"],
  prompt="Which statements about prototyping are correct?" + SA,
  options=[("It involves end users during the process.", "Right."),
           ("Prototypes are used to try out ideas, to learn from, and to get feedback.", "Right."),
           ("Prototypes are often discarded.", "Right: they are for learning, not shipping."),
           ("It is a complete methodology that replaces the SDLC.", "Wrong: the slide says it is NOT a complete methodology, but a way of tackling stages in others.")],
  ans=[0, 1, 2], explain="Jan 2024 Q4 (adapted). Feedback from prototypes can make the initial plans be reassessed.",
  know=["sd-sdlc"], src="SDLC s13"),

Q(id="S1-05", topic="W1", name="Scrum", tags=["agile"],
  prompt="Which statement about Scrum is correct?",
  options=[("Scrum has a planning meeting at the beginning of the sprint.", "Right: the sprint planning meeting chooses the items and tasks."),
           ("Scrum is based on long fixed-length sprints.", "Sprints are SHORT: typically 2-4 weeks."),
           ("Scrum doesn't have regular meetings every day.", "It does: the daily scrum."),
           ("Scrum doesn't need a final review meeting because quality is expected.", "There is a sprint review meeting with a demonstration.")],
  ans=[0], explain="Class test 2026/27 Q2 (official answer D).",
  know=["sd-agile"], src="SDLC s16; class test Q2"),

Q(id="S1-06", topic="W1", name="navigator", tags=["agile"],
  prompt="In pair programming, who is responsible for the overall direction of the programming?",
  options=[("The navigator", "Right: the navigator thinks about strategy while the driver types."),
           ("The driver", "The driver is the one actually typing the code."),
           ("The project owner", "That is a Scrum role, not part of pair programming."),
           ("Neither: the roles are fixed by the team leader", "There are two roles, and they are swapped periodically.")],
  ans=[0], explain="Class test Q8 mark scheme: two people, one task, one workstation; driver types; navigator directs; roles reversed periodically.",
  know=["sd-agile"], src="SDLC s17; class test Q8"),

Q(id="S1-07", topic="W1", name="inner vs static nested", tags=["nested"],
  prompt="Which statement about inner classes and static nested classes is correct?",
  options=[("An inner class can access the instance members of the enclosing class.", "Right: that is what makes it an inner class."),
           ("An inner class can be accessed using the name of the enclosing class.", "That is a static nested class; an inner class needs an instance."),
           ("A static nested class is accessed using an instance of the enclosing class.", "It is reached through the class name: new Car.Gearbox()."),
           ("A static nested class can access the instance members of the enclosing class.", "It has no enclosing instance, so it can't.")],
  ans=[0], explain="Class test 2026/27 Q3 (official answer D).",
  know=["sd-nested"], src="Nested classes s8-12; class test Q3"),

Q(id="S1-08", topic="W1", name="creating nested objects", tags=["nested"],
  code="class Car {\n    static class Gearbox { }\n    class Engine { }\n}\n// elsewhere:  Car car = new Car();",
  prompt="Which lines compile when written outside `Car` (after `Car car = new Car();`)?" + SA,
  options=[("`Car.Engine e = car.new Engine();`", "Right: an inner class is created through an instance."),
           ("`Car.Gearbox g = new Car.Gearbox();`", "Right: a static nested class is created through the class name."),
           ("`Car.Engine e = new Car.Engine();`", "Doesn't compile: an inner class needs an enclosing instance."),
           ("`Car.Gearbox g = car.new Gearbox();`", "Doesn't compile: a static nested class has no enclosing instance.")],
  ans=[0, 1], explain="Static nested: Outer.Nested via the class. Inner: outerObject.new Inner().",
  know=["sd-nested"], src="Nested classes s11-12",
  check=JCOMP("class T { void m() { Car car = new Car(); XXXX } }", CAR)),

Q(id="S1-09", topic="W1", name="local classes", tags=["nested"],
  prompt="Which statements about local classes are correct?" + SA,
  options=[("They are defined within a block, usually a method.", "Right."),
           ("They can access all the members of the enclosing class instance.", "Right: like inner classes."),
           ("Their declarations can contain the public access modifier.", "Wrong: public, protected, private and static are not allowed."),
           ("They can assign new values to the method's local variables.", "Wrong: they can only use local variables that are final or effectively final.")],
  ans=[0, 1], explain="Jan 2023 Q4 (adapted).",
  know=["sd-local-anon"], src="Nested classes s15-16"),

Q(id="S1-10", topic="W1", name="anonymous classes", tags=["nested"],
  prompt="Which statements about anonymous classes are correct?" + SA,
  options=[("They are declared without any class name.", "Right."),
           ("They can be declared and instantiated inside the argument of a method call.", "Right: the slides' b.doStuff(new Foo() { ... }) example."),
           ("Implementing an interface, they pass arguments to the interface's constructor.", "Wrong: an interface has no constructor, so the parentheses are empty."),
           ("They may be declared with a class name.", "Wrong: then it would not be anonymous.")],
  ans=[0, 1], explain="Jan 2023 Q5 (adapted).",
  know=["sd-local-anon"], src="Nested classes s17-21"),

# =============================== Week 2: Concurrency I and II ===============================
Q(id="S2-01", topic="W2", name="threads", tags=["threads"],
  prompt="Which statements about multithreading are correct?" + SA,
  options=[("A thread can be treated as a lightweight process.", "Right."),
           ("The OS can run multiple threads virtually in parallel on a single processor.", "Right: by switching between them."),
           ("The OS can run multiple threads actually in parallel on a multi-core processor.", "Right."),
           ("Each thread of a process has its own separate memory space.", "Wrong: threads of one process SHARE its memory space; that is why they are useful (and dangerous).")],
  ans=[0, 1, 2], explain="Jan 2023 Q6 (adapted).",
  know=["sd-threads"], src="Concurrency1 s6-8"),

Q(id="S2-02", topic="W2", name="race condition", tags=["threads"],
  prompt="Which statements about race conditions are correct?" + SA,
  options=[("They happen when two or more threads try to change data at the same time.", "Right."),
           ("They can be avoided with synchronized blocks or synchronized methods.", "Right."),
           ("They happen whenever one thread changes data.", "Wrong: one thread alone cannot race."),
           ("They can't be avoided.", "Wrong: synchronisation avoids them.")],
  ans=[0, 1], explain="Jan 2023 Q7. The result depends on the timing of the threads' read-calculate-write steps.",
  know=["sd-race"], src="Concurrency1 s17-28"),

Q(id="S2-03", topic="W2", name="start vs run", tags=["threads"],
  code=START_RUN,
  prompt="What does this program print? (Lines are shown separated by spaces.)",
  options=[("`main Thread-0`", "Right: run() is an ordinary call on the main thread; start() makes the new thread Thread-0."),
           ("`Thread-0 Thread-0`", "run() does not start a thread, so the first line is main."),
           ("`Thread-0 main`", "The order is run() first, on main."),
           ("`main main`", "start() really does start a new thread.")],
  ans=[0], explain="Only start() creates a new thread, which then calls run(). Calling run() yourself runs it on the current thread.",
  know=["sd-threads"], src="Concurrency1 s13",
  check=JOUT(START_RUN)),

Q(id="S2-04", topic="W2", name="liveness", tags=["liveness"],
  prompt="Which of these are liveness problems?" + SA,
  options=[("Deadlock", "Right."), ("Starvation", "Right."), ("Livelock", "Right."),
           ("A race condition", "Wrong: that is a SAFETY problem (a wrong result), not a liveness one (no progress).")],
  ans=[0, 1, 2], explain="Jan 2023 Q8, Jan 2024 Q10. Safety: bad things don't happen. Liveness: good things happen eventually.",
  know=["sd-liveness", "sd-threads"], src="Concurrency1 s11; Concurrency2 s3-7"),

Q(id="S2-05", topic="W2", name="starvation", tags=["liveness"],
  prompt="A logging thread calls an object's synchronized method thousands of times a second, so a reporting thread rarely gets to call the same object's synchronized methods. What is this?",
  options=[("Starvation", "Right: the greedy thread keeps the shared resource busy."),
           ("Deadlock", "In a deadlock no thread progresses; here the logging thread does."),
           ("Livelock", "Livelock is two threads too busy responding to each other."),
           ("A race condition", "The methods are synchronized, so there is no race on the data.")],
  ans=[0], explain="Starvation: a thread can't gain regular access to shared resources because another thread frequently calls the object's methods.",
  know=["sd-liveness"], src="Concurrency2 s5"),

Q(id="S2-06", topic="W2", name="wait vs sleep", tags=["thread-management"],
  prompt="Which statements about wait() and sleep() are correct?" + SA,
  options=[("wait() releases the monitor (lock) and doesn't sacrifice the remainder of its time slice.", "Right."),
           ("wait() must occur in a block synchronized on the monitor object.", "Right."),
           ("sleep() releases the monitor (lock) when called.", "Wrong: sleep keeps the lock."),
           ("sleep() must occur in a synchronized block or method.", "Wrong: sleep can be called anywhere.")],
  ans=[0, 1], explain="Jan 2023 Q9. sleep keeps the lock and gives up its time slice; only an interrupt wakes it.",
  know=["sd-wait-sleep"], src="Concurrency2 s15"),

Q(id="S2-07", topic="W2", name="thread lifecycle", tags=["thread-management"],
  prompt="Which statements about the thread lifecycle are correct?" + SA,
  options=[("The thread scheduler selects a thread to go from the runnable to the running state.", "Right."),
           ("In the running state, a thread starts executing by entering the run() method.", "Right."),
           ("A thread is alive while it is in the waiting state.", "Right: it is alive from start() until it is dead."),
           ("A thread created with the new operator is immediately in the runnable state.", "Wrong: it is in the new state until start() is called.")],
  ans=[0, 1, 2], explain="Jan 2023 Q10 and the Concurrency II exercise.",
  know=["sd-wait-sleep"], src="Concurrency2 s16, s23"),

Q(id="S2-08", topic="W2", name="yield", tags=["thread-management"],
  prompt="When a thread calls yield(), what state change happens?",
  options=[("From the running state to the runnable state", "Right: it pauses to let other threads of the same priority run."),
           ("From the new state to the running state", "That needs start() and the scheduler."),
           ("From the running state to the waiting state", "That is wait()."),
           ("From the waiting state to the runnable state", "That is what notify() causes.")],
  ans=[0], explain="Jan 2023 Q49. If no other thread of the same priority needs to run, the yielding thread just continues.",
  know=["sd-wait-sleep"], src="Concurrency2 s18"),

Q(id="S2-09", topic="W2", name="notify", tags=["thread-management"],
  prompt="What does notify() do?",
  options=[("Wakes up one single thread that called wait() on the same object.", "Right."),
           ("Wakes up all the threads that called wait() on the same object.", "That is notifyAll()."),
           ("Makes all threads wait for a condition on the same object.", "That is the waiting side, wait()."),
           ("Interrupts a sleeping thread.", "Only interrupt() wakes a sleeping thread.")],
  ans=[0], explain="Jan 2024 Q18. notify() and notifyAll() must be called from synchronized code.",
  know=["sd-wait-sleep"], src="Concurrency2 s9-12"),

Q(id="S2-10", topic="W2", name="Lock interface", tags=["thread-management"],
  prompt="Which statements about the Lock interface are correct?" + SA,
  options=[("Two or more objects can share a lock.", "Right."),
           ("One object can have multiple locks.", "Right."),
           ("A Lock is released automatically, like synchronized.", "Wrong: you call unlock() yourself, in a finally block."),
           ("Two or more objects can't share a lock.", "Wrong: with Lock objects they can.")],
  ans=[0, 1], explain="Jan 2023 Q50. With synchronized the lock exists but isn't seen; Lock makes it an object you create, move and release.",
  know=["sd-wait-sleep"], src="Concurrency2 s21-22"),

# =============================== Week 3: Concurrency III, testing fundamentals ===============================
Q(id="S3-01", topic="W3", name="thread confinement", tags=["visibility"],
  prompt="Which statements about thread confinement are correct?" + SA,
  options=[("It is a way to ensure thread-safety.", "Right: one of the simplest."),
           ("It means the data is only used by a single thread.", "Right."),
           ("It means the data can be used by several threads at the same time.", "Wrong: that is the opposite."),
           ("It is added by the compiler automatically.", "Wrong: it is an element of the program's design.")],
  ans=[0, 1], explain="Jan 2023 Q12 (adapted). If data is never shared, there is no race on it.",
  know=["sd-visibility"], src="Concurrency3 s14"),

Q(id="S3-02", topic="W3", name="volatile", tags=["visibility"],
  prompt="Which statement about the volatile keyword is correct?",
  options=[("It is used in a variable declaration.", "Right: e.g. private volatile boolean done;"),
           ("It is used in a method declaration.", "That is synchronized; volatile applies to variables."),
           ("It makes count++ atomic.", "volatile gives visibility, not atomicity."),
           ("It is used only to deal with starvation.", "It deals with stale data (visibility).")],
  ans=[0], explain="Jan 2024 Q17. A volatile read always sees the last write, so a stop flag is seen by the worker thread.",
  know=["sd-visibility"], src="Concurrency3 s10-11"),

Q(id="S3-03", topic="W3", name="AtomicInteger", tags=["visibility"],
  code=ATOMIC,
  prompt="What does this program print?",
  options=[("`11 11 16`", "Right: incrementAndGet returns the new value (11); getAndAdd returns the old value (11) and adds 5."),
           ("`10 11 16`", "incrementAndGet returns the UPDATED value."),
           ("`11 16 16`", "getAndAdd returns the value BEFORE adding."),
           ("`11 11 15`", "n was 11 before adding 5.")],
  ans=[0], explain="XAndGet does X and returns the new value; getAndX returns the old value, then does X.",
  know=["sd-visibility"], src="Concurrency3 s6-7",
  check=JOUT(ATOMIC)),

Q(id="S3-04", topic="W3", name="publishing", tags=["visibility"],
  prompt="Publishing an object is making it available outside its current scope. Which of these publish an object?" + SA,
  options=[("Storing a reference to it where other code can find it", "Right."),
           ("Returning it from a non-private method", "Right."),
           ("Passing it to a method in another class", "Right."),
           ("Using it only inside a private method of its own class", "Wrong: it never leaves the class.")],
  ans=[0, 1, 2], explain="The Concurrency III exercise. Anything reachable from a published object through non-private fields is published too.",
  know=["sd-visibility"], src="Concurrency3 s12-13, s20"),

Q(id="S3-05", topic="W3", name="V-model unit tests", tags=["testing"],
  prompt="In the V-model, in which phase can unit tests be written?",
  options=[("The detailed design phase", "Right: detailed design pairs with unit testing, and the slide says tests can be written once it exists."),
           ("The requirements analysis phase", "That is where UAT plans are written."),
           ("The high-level design phase", "That pairs with subsystem verification."),
           ("The concept of operations phase", "That pairs with system validation.")],
  ans=[0], explain="Jan 2023 Q18.",
  know=["sd-vmodel"], src="Testing s4, s7"),

Q(id="S3-06", topic="W3", name="testing levels", tags=["testing"],
  prompt="Which statements about the levels of testing are correct?" + SA,
  options=[("Unit testing tests individual blocks of code.", "Right."),
           ("System testing tests the entire system as a whole.", "Right."),
           ("User acceptance testing ensures the delivered system meets the user's requirements.", "Right: it is a validation activity."),
           ("Integration testing tests the entire system as a whole.", "Wrong: it tests components grouped together; the whole system is system testing.")],
  ans=[0, 1, 2], explain="Jan 2023 Q19.",
  know=["sd-vmodel"], src="Testing s8-12"),

Q(id="S3-07", topic="W3", name="white vs black box", tags=["testing"],
  prompt="Which statements about white box and black box testing are correct?" + SA,
  options=[("White box testing may lead to bias in designing tests.", "Right: knowing the code influences the tests."),
           ("In black box testing, tests may cover only a small number of paths through the program.", "Right."),
           ("Black box testing may lead to bias in designing tests.", "Wrong: with no knowledge of the internals there is no programmer bias."),
           ("In white box testing, tests can only cover a small number of paths.", "Wrong: seeing the code lets you design tests for many paths.")],
  ans=[0, 1], explain="Jan 2023 Q20.",
  know=["sd-testing-kinds"], src="Testing s16"),

Q(id="S3-08", topic="W3", name="decision coverage", tags=["testing"],
  code="public int exampleMethod(int a, int b) {\n    int c = -1;\n    if ((a >= 0) && (b > 0)) {\n        c = a * b;\n    }\n    return c;\n}",
  prompt="Which set of calls gives DECISION coverage of exampleMethod?",
  options=[("exampleMethod(0, 1) and exampleMethod(0, 0)", "Right: the if is taken once true and once false."),
           ("exampleMethod(0, 1) and exampleMethod(2, 3)", "Both calls make the condition true; the false edge is never taken."),
           ("exampleMethod(-1, 0) and exampleMethod(0, -1)", "Both calls make the condition false; the true edge is never taken."),
           ("exampleMethod(5, 5) and exampleMethod(1, 1)", "Both take the true edge.")],
  ans=[0], explain="Decision coverage: every decision edge (if and else) is traversed. The slide uses (0,1) and (0,0).",
  know=["sd-testing-kinds"], src="Testing s20-21", check=COV),

Q(id="S3-09", topic="W3", name="static testing", tags=["testing"],
  prompt="Which statement about static and dynamic testing is correct?",
  options=[("Static testing is performed by assessing documents, such as reviews and walkthroughs.", "Right."),
           ("Static testing involves executing program code.", "That is dynamic testing."),
           ("Dynamic testing means reviewing every document about the system.", "That is static testing."),
           ("Static testing means trying every possible input.", "No testing can try every input.")],
  ans=[0], explain="Jan 2024 Q31 (adapted).",
  know=["sd-testing-kinds"], src="Testing s15"),

# =============================== Week 4: JUnit, mocks, suites, TDD ===============================
Q(id="S4-01", topic="W4", name="Right-BICEP", tags=["junit"],
  prompt="With Right-BICEP, which questions should you ask when you prepare unit tests?" + SA,
  options=[("Are all the boundary conditions correct?", "Right: B."),
           ("Can you check the inverse relationships?", "Right: I."),
           ("Can you cross-check the results using some other means?", "Right: C."),
           ("Have the tests been written after all the code is finished?", "Wrong: tests are written before or alongside the code, never afterwards.")],
  ans=[0, 1, 2], explain="Right (boundary results right?), Boundary conditions, Inverse relationships, Cross-check, force Error conditions, Performance within bounds.",
  know=["sd-junit"], src="JUnit s5-7"),

Q(id="S4-02", topic="W4", name="good tests", tags=["junit"],
  prompt="Which are properties of good tests?" + SA,
  options=[("Automatic", "Right."), ("Repeatable", "Right: the same results every time."),
           ("Manual", "Wrong: they should run automatically."),
           ("Dependent on each other, so they run in a fixed order", "Wrong: they should be independent of each other and of the environment.")],
  ans=[0, 1], explain="Jan 2023 Q22 (adapted). Automatic, thorough, repeatable, independent, professional.",
  know=["sd-junit"], src="JUnit s8"),

Q(id="S4-03", topic="W4", name="failing tests", tags=["junit"],
  prompt="Which are good practices of unit testing?" + SA,
  options=[("Don't continue to add features to the code while tests are failing.", "Right."),
           ("Fix any test as soon as it fails.", "Right."),
           ("Carry on adding features and fix the failing tests at the end.", "Wrong: under no circumstances add features while tests fail."),
           ("A test must contain at least one assertion to be valid.", "Wrong: @Test(expected = ...) tests have none.")],
  ans=[0, 1], explain="Jan 2023 Q23 (adapted).",
  know=["sd-junit"], src="JUnit s14, s18"),

Q(id="S4-04", topic="W4", name="annotations", tags=["junit"],
  prompt="Which statements about JUnit 4 annotations are correct?" + SA,
  options=[("@BeforeClass and @AfterClass run once before and after the entire test class.", "Right."),
           ("@Before and @After run before and after each test.", "Right."),
           ("@SuiteClasses specifies that no classes are to be run.", "Wrong: it lists the classes to run."),
           ("A test method must have a name starting with test.", "Wrong: in JUnit 4, @Test marks the method; the prefix is only a convention.")],
  ans=[0, 1], explain="Jan 2024 Q35 (adapted).",
  know=["sd-junit", "sd-mock-tdd"], src="JUnit s11, s19; Test Suites s11"),

Q(id="S4-05", topic="W4", name="when to mock", tags=["mocks-tdd"],
  prompt="When should mock objects be used?" + SA,
  options=[("When the real object has non-deterministic behaviour", "Right."),
           ("When the real object is difficult to set up", "Right."),
           ("When the real object doesn't yet exist", "Right."),
           ("When the real object is fast, simple and deterministic", "Wrong: then the real object is fine to use.")],
  ans=[0, 1, 2], explain="Jan 2023 Q24 (adapted). Also: hard-to-trigger behaviour, slow, has a user interface.",
  know=["sd-mock-tdd"], src="Test Suites s4"),

Q(id="S4-06", topic="W4", name="TDD", tags=["mocks-tdd"],
  prompt="Which statements about test-driven development are correct?" + SA,
  options=[("It can help you design your code better.", "Right."),
           ("You design the code from the user's point of view.", "Right."),
           ("The developed code is easier to test.", "Right."),
           ("You design the code from the developer's point of view.", "Wrong: the slide says the user's perspective, not the developer's.")],
  ans=[0, 1, 2], explain="Class test 2026/27 Q6 (official answer A, C, D).",
  know=["sd-mock-tdd"], src="Test Suites s14-15; class test Q6"),

Q(id="S4-07", topic="W4", name="categories", tags=["junit"],
  code="public static class A {\n    @Test public void a() { fail(); }\n    @Category(SlowTests.class) @Test public void b() {}\n    @Category({FastTests.class, SmokeTests.class}) @Test public void c() {}\n}\n@Category({SlowTests.class, FastTests.class})\npublic static class B { @Test public void d() {} }\n\n@RunWith(Categories.class)\n@IncludeCategory(SmokeTests.class)\n@SuiteClasses({A.class, B.class})\npublic static class SmokeSuite {}",
  prompt="Which test(s) does SmokeSuite run?",
  options=[("Only A.c", "Right: c is the only test in SmokeTests."),
           ("A.c and B.d", "B is in SlowTests and FastTests, not SmokeTests."),
           ("A.b and B.d", "Those are the SlowTests."),
           ("All four", "IncludeCategory runs only the named category.")],
  ans=[0], explain="A category on a class applies to all its tests; on a method, to that test only.",
  know=["sd-mock-tdd"], src="Test Suites s12-13"),

Q(id="S4-08", topic="W4", name="mock steps", tags=["mocks-tdd"],
  prompt="What is the first step in implementing a mock object, according to the slides?",
  options=[("Use an interface to describe the object.", "Right: then production code and the mock both implement it."),
           ("Subclass the production class and override every method.", "The slides use an interface, not a subclass."),
           ("Write the unit tests after the mock is finished.", "That is not a step of implementing the mock."),
           ("Replace the real object in the production code.", "Production code keeps the real implementation.")],
  ans=[0], explain="1. An interface describes the object. 2. Implement it for production code. 3. Implement it in a mock object for unit testing.",
  know=["sd-mock-tdd"], src="Test Suites s4-7"),

# =============================== Week 5: version control, events ===============================
Q(id="S5-01", topic="W5", name="why version control", tags=["vcs"],
  prompt="Which statements about version control are correct?" + SA,
  options=[("It allows multiple developers to work on the same code base in a controlled manner.", "Right."),
           ("It can support multiple releases at the same time.", "Right: no need to freeze development before a release."),
           ("Class files of Java programs need to be stored in the version control system.", "Wrong: generated files are not stored."),
           ("It cannot record who made a change.", "Wrong: it keeps a record of changes, so you can find who wrote surprising code.")],
  ans=[0, 1], explain="Jan 2023 Q13, Jan 2024 Q19 (adapted).",
  know=["sd-vcs"], src="VC s5, s8"),

Q(id="S5-02", topic="W5", name="centralised vs distributed", tags=["vcs"],
  prompt="Which statements about centralised and distributed version control are correct?" + SA,
  options=[("A centralised system has one repository.", "Right."),
           ("A centralised system may have multiple workstations.", "Right: many clients, one server."),
           ("In a distributed system, developers push changes and pull updates.", "Right."),
           ("A distributed system has exactly one repository.", "Wrong: it has many.")],
  ans=[0, 1, 2], explain="Jan 2023 Q14 (adapted). In a centralised system, others see your changes as soon as you commit.",
  know=["sd-vcs"], src="VC s6, s10"),

Q(id="S5-03", topic="W5", name="VCS good practice", tags=["vcs"],
  prompt="Which are good practices when using a version control system?" + SA,
  options=[("Always use the version control tools to copy, rename and delete files.", "Right: even if you can reach the server directly."),
           ("Keep each project in a distinct directory in the repository.", "Right."),
           ("Edit files directly on the server to save time.", "Wrong: always go through the version control tools."),
           ("Only use it for source code.", "Wrong: the slide says don't just use it for code.")],
  ans=[0, 1], explain="Jan 2023 Q15 (adapted).",
  know=["sd-vcs"], src="VC s20"),

Q(id="S5-04", topic="W5", name="strict locking", tags=["vcs"],
  prompt="What happens under strict locking?",
  options=[("Only one developer can change a file at any one time.", "Right."),
           ("Two or more developers can change a file at the same time.", "That is optimistic locking."),
           ("All files can be changed, and you update before committing if the file changed.", "That is optimistic locking."),
           ("Files can never be changed once committed.", "Files are changed all the time; strict locking controls who.")],
  ans=[0], explain="Jan 2024 Q24.",
  know=["sd-vcs"], src="VC s17"),

Q(id="S5-05", topic="W5", name="merging", tags=["vcs"],
  prompt="Which statement about version control operations is correct?",
  options=[("Merging brings changes made in a branch back into the main trunk.", "Right: so a bug fixed in a release also fixes the trunk."),
           ("Forking and branching are exactly the same operation.", "A fork is an independent line of development, historically a team split."),
           ("Commit and update are exactly the same operation.", "Commit sends your changes; update brings in others'."),
           ("Branching deletes the trunk's history.", "Each branch tracks its own history; the trunk keeps its own.")],
  ans=[0], explain="Jan 2024 Q21 (adapted).",
  know=["sd-vcs"], src="VC s13-16"),

Q(id="S5-06", topic="W5", name="polling vs events", tags=["events"],
  prompt="Which statements about polling and event-driven programming are correct?" + SA,
  options=[("Polling is easy to implement.", "Right."),
           ("Event-driven programming is more complex to implement than polling.", "Right."),
           ("Event-driven programming is wasteful of system resources.", "Wrong: polling is the wasteful one."),
           ("Polling makes much better use of system resources than event-driven programming.", "Wrong: event-driven programming releases resources until notified.")],
  ans=[0, 1], explain="Jan 2023 Q16.",
  know=["sd-events"], src="Events s5"),

Q(id="S5-07", topic="W5", name="delegation model", tags=["events"],
  prompt="Which statements about Java's delegation model are correct?" + SA,
  options=[("The source is an object that generates an event.", "Right."),
           ("It involves three objects: source, event and listener.", "Right."),
           ("The event is the object that is notified of an event occurring.", "Wrong: that is the listener."),
           ("The listener is the object that contains information about the state change.", "Wrong: that is the event object.")],
  ans=[0, 1], explain="Jan 2023 Q17.",
  know=["sd-events"], src="Events s9"),

Q(id="S5-08", topic="W5", name="listeners", tags=["events"],
  prompt="Which statements about event listeners are correct?" + SA,
  options=[("An event listener is an object that is notified of an event occurring.", "Right."),
           ("An event listener may have multiple event notification methods.", "Right: KeyListener has keyPressed, keyReleased, keyTyped."),
           ("Listeners don't use extra resources checking whether events have happened.", "Right: that is the point of event-driven code."),
           ("The listener is the only object the delegation model needs.", "Wrong: a source and an event object are needed too.")],
  ans=[0, 1, 2], explain="Jan 2024 Q28.",
  know=["sd-events"], src="Events s9, s12-13"),

Q(id="S5-09", topic="W5", name="notification signature", tags=["events"],
  prompt="What is the typical signature of an event notification method?",
  options=[("`public void specificEvent(EventCategoryNameEvent e)`", "Right: e.g. public void actionPerformed(ActionEvent e)."),
           ("`public void addEventCategoryListener(EventCategoryListener l)`", "That is how a SOURCE registers a listener."),
           ("`private static void specificEvent(EventCategoryListener e)`", "It is a public instance method taking the event."),
           ("`public EventCategoryNameEvent specificEvent()`", "It receives the event as an argument and returns nothing.")],
  ans=[0], explain="Jan 2024 Q32 (adapted).",
  know=["sd-events"], src="Events s13, s15"),

# =============================== Week 7: design patterns I and II ===============================
Q(id="S7-01", topic="W7", name="design patterns", tags=["patterns"],
  prompt="Which statements about design patterns are correct?" + SA,
  options=[("They are concerned with experience reuse.", "Right."),
           ("Some are based on 'program to an interface, not an implementation'.", "Right."),
           ("Some are based on 'identify what varies and separate it from what stays the same'.", "Right."),
           ("They are mainly concerned with code reuse.", "Wrong: the slide says experience reuse rather than code reuse.")],
  ans=[0, 1, 2], explain="Jan 2023 Q26.",
  know=["sd-patterns"], src="Design Patterns1 s4-5"),

Q(id="S7-02", topic="W7", name="creational", tags=["patterns"],
  prompt="Which of these are creational patterns?" + SA,
  options=[("Factory", "Right."), ("Singleton", "Right."),
           ("Decorator", "Wrong: structural."), ("Command", "Wrong: behavioural.")],
  ans=[0, 1], explain="Jan 2023 Q27. Creational: Factory, Abstract Factory, Singleton, Prototype, Builder.",
  know=["sd-patterns"], src="Design Patterns1 s6"),

Q(id="S7-03", topic="W7", name="factory vs abstract factory", tags=["patterns"],
  prompt="Which statements about the Factory and Abstract Factory patterns are correct?" + SA,
  options=[("The Factory pattern uses inheritance.", "Right: subclasses override the factory method."),
           ("The Abstract Factory pattern uses composition.", "Right: an object that creates a family of products is passed in."),
           ("The Factory pattern uses composition.", "Wrong."),
           ("The Abstract Factory pattern uses inheritance.", "Wrong: the slide says composition.")],
  ans=[0, 1], explain="Jan 2023 Q28.",
  know=["sd-factory"], src="Design Patterns1 s25"),

Q(id="S7-04", topic="W7", name="builder", tags=["patterns"],
  prompt="Which statements about the Builder pattern are correct?" + SA,
  options=[("It encapsulates the way a complex object is constructed.", "Right."),
           ("It allows objects to be constructed in a multistep and varying process.", "Right."),
           ("It hides the internal representation of the product from the client.", "Right."),
           ("It constructs the complete object in one step.", "Wrong: that is the Factory pattern.")],
  ans=[0, 1, 2], explain="Jan 2023 Q29-30 (adapted).",
  know=["sd-builder-singleton"], src="Design Patterns2 s12-13"),

Q(id="S7-05", topic="W7", name="singleton", tags=["patterns"],
  prompt="Which statements about the Singleton pattern are correct?" + SA,
  options=[("The singleton class has only one instance.", "Right."),
           ("It provides a global point of access to that instance.", "Right."),
           ("It uses a private static variable to hold the instance.", "Right."),
           ("It belongs to the structural patterns.", "Wrong: Singleton is creational.")],
  ans=[0, 1, 2], explain="Class test 2026/27 Q4 (official A, B, C); Jan 2024 Q38.",
  know=["sd-builder-singleton"], src="Design Patterns2 s14-15; class test Q4"),

Q(id="S7-06", topic="W7", name="factory roles", tags=["patterns"],
  prompt="Which of these is a participant in the Factory pattern?",
  options=[("Product", "Right: alongside ConcreteProduct, Creator and ConcreteCreator."),
           ("Director", "That is from the Builder pattern."),
           ("ConcreteBuilder", "That is from the Builder pattern."),
           ("Invoker", "That is from the Command pattern.")],
  ans=[0], explain="Jan 2024 Q39 (adapted).",
  know=["sd-factory"], src="Design Patterns1 s20"),

Q(id="S7-07", topic="W7", name="singleton code", tags=["patterns"],
  code=SINGLE,
  prompt="What does this program print?",
  options=[("`true`", "Right: getInstance() creates the object once and then returns the same one."),
           ("`false`", "The second call finds instance is no longer null."),
           ("`(does not compile)`", "Logger's own static method may call its private constructor."),
           ("`null`", "The program prints the result of ==, a boolean.")],
  ans=[0], explain="Lazy initialisation: the instance is created on the first call only.",
  know=["sd-builder-singleton"], src="Design Patterns2 s17",
  check=JOUT(SINGLE)),

Q(id="S7-08", topic="W7", name="factory vs builder", tags=["patterns"],
  prompt="Which statements about the Factory and Builder patterns are correct?" + SA,
  options=[("The Factory pattern constructs a complete object in one step.", "Right."),
           ("The Builder pattern constructs a complex object step by step.", "Right."),
           ("The Factory pattern constructs a complete object step by step.", "Wrong: in one shot."),
           ("The Builder pattern constructs a complete object in one step.", "Wrong: step by step.")],
  ans=[0, 1], explain="Jan 2023 Q30.",
  know=["sd-factory", "sd-builder-singleton"], src="Design Patterns2 s12"),

# =============================== Week 8: design patterns III, generics ===============================
Q(id="S8-01", topic="W8", name="decorator features", tags=["patterns"],
  prompt="Which are features of the Decorator pattern?" + SA,
  options=[("Decorators can add functionality to objects without altering their structure.", "Right."),
           ("It adheres to the open-closed principle.", "Right: new decorators extend behaviour without modifying existing classes."),
           ("It uses inheritance to add behaviours.", "Wrong: behaviour comes from composition (wrapping); inheritance only matches the type."),
           ("It doesn't adhere to the open-closed principle.", "Wrong.")],
  ans=[0, 1], explain="Class test 2026/27 Q7 (official answer A, C).",
  know=["sd-decorator-command"], src="Design Patterns3 s8-16; class test Q7"),

Q(id="S8-02", topic="W8", name="decorators", tags=["patterns"],
  prompt="Which statements about decorators are correct?" + SA,
  options=[("An object can be wrapped by one decorator.", "Right (and by more than one)."),
           ("Decorators have the same supertype as the objects they decorate.", "Right."),
           ("An object can't be wrapped by more than one decorator.", "Wrong: DarkRoast + Mocha + Mocha + Whip."),
           ("Objects can't be decorated at runtime.", "Wrong: decoration happens at runtime.")],
  ans=[0, 1], explain="Jan 2023 Q31.",
  know=["sd-decorator-command"], src="Design Patterns3 s16"),

Q(id="S8-03", topic="W8", name="structural", tags=["patterns"],
  prompt="Which of these are structural patterns?" + SA,
  options=[("Bridge", "Right."), ("Decorator", "Right."), ("Adapter", "Right."),
           ("Singleton", "Wrong: creational.")],
  ans=[0, 1, 2], explain="Jan 2024 Q37.",
  know=["sd-patterns"], src="Design Patterns1 s6"),

Q(id="S8-04", topic="W8", name="command roles", tags=["patterns"],
  prompt="In the Command pattern, which participant holds a command and asks it to carry out the request by calling execute()?",
  options=[("The Invoker", "Right: e.g. the remote control button."),
           ("The Receiver", "The Receiver does the actual work."),
           ("The Client", "The Client creates the ConcreteCommand and sets its Receiver."),
           ("The ConcreteCommand", "It binds the action to the Receiver; it is the thing that gets executed.")],
  ans=[0], explain="Invoker → Command.execute() → ConcreteCommand calls actions on the Receiver.",
  know=["sd-decorator-command"], src="Design Patterns3 s17-19"),

Q(id="S8-05", topic="W8", name="generics advantages", tags=["generics"],
  prompt="Which are advantages of generics in Java?" + SA,
  options=[("Algorithms can be written for types to be specified at a later point.", "Right."),
           ("They remove the requirement to cast objects.", "Right."),
           ("They allow compile-time checking of types.", "Right."),
           ("They allow runtime checking of generic types.", "Wrong: type erasure removes the type arguments; the checking is at compile time.")],
  ans=[0, 1, 2], explain="Class test 2026/27 Q5 (official answer A, B, C).",
  know=["sd-generics"], src="Generics s3; class test Q5"),

Q(id="S8-06", topic="W8", name="generic subtyping", tags=["generics"],
  code="class Container<T> { ... }",
  prompt="Which declarations compile?" + SA,
  options=[("`Container<? extends Number> c = new Container<Double>();`", "Right: the wildcard accepts any subtype of Number."),
           ("`Container<Number> c = new Container<Number>();`", "Right."),
           ("`Container<Number> c = new Container<Double>();`", "Doesn't compile: Container<Double> is not a subtype of Container<Number>."),
           ("`Container<double> c = new Container<>();`", "Doesn't compile: type arguments must be reference types.")],
  ans=[0, 1], explain="Double is a subtype of Number, but Container<Double> is not a subtype of Container<Number>.",
  know=["sd-generics"], src="Generics s14",
  check=JCOMP("class T { void m() { XXXX } }", CONTAINER)),

Q(id="S8-07", topic="W8", name="type erasure", tags=["generics"],
  prompt="Which statement about type erasure is correct?",
  options=[("Generic type information is erased during compilation to bytecode.", "Right: Spoon<Gold> becomes the raw type Spoon."),
           ("Type erasure happens when the program runs.", "It happens at compile time."),
           ("Type erasure lets the JVM check type arguments at runtime.", "The type arguments are gone at runtime."),
           ("Type erasure is a generic class parameterised over error types.", "That is not what it is.")],
  ans=[0], explain="Jan 2024 Q43. Erasure keeps new generic code compatible with older bytecode.",
  know=["sd-generics"], src="Generics s15-16"),

Q(id="S8-08", topic="W8", name="generic types", tags=["generics"],
  prompt="Which statements about generic types are correct?" + SA,
  options=[("A generic type is a generic class or interface that is parameterised over types.", "Right."),
           ("For a generic method, the type parameter goes after the modifiers and before the return type.", "Right: public static <S> void m(S s)."),
           ("Container<Double> and Container<Integer> are subtypes of Container<Number>.", "Wrong: they are subtypes of Container<? extends Number>."),
           ("By convention, type parameters are single lowercase letters.", "Wrong: single UPPERCASE letters (E, K, N, T, V).")],
  ans=[0, 1], explain="Jan 2024 Q42, Jan 2023 Q33 (adapted).",
  know=["sd-generics"], src="Generics s7-14"),

# =============================== Week 9: collections, reflection ===============================
Q(id="S9-01", topic="W9", name="set bulk operations", tags=["collections"],
  prompt="s1 and s2 are sets. Which statements are correct?" + SA,
  options=[("s1.containsAll(s2) returns true if s2 is a subset of s1.", "Right."),
           ("s1.addAll(s2) transforms s1 into the union of s1 and s2.", "Right."),
           ("s1.removeAll(s2) transforms s1 into the intersection of s1 and s2.", "Wrong: that is retainAll; removeAll gives the difference."),
           ("s1.addAll(s2) transforms s1 into the intersection of s1 and s2.", "Wrong: union.")],
  ans=[0, 1], explain="Jan 2023 Q34, Jan 2024 Q44.",
  know=["sd-collections"], src="Collections s5-7"),

Q(id="S9-02", topic="W9", name="set implementations", tags=["collections"],
  prompt="Which statements about Set implementations are correct?" + SA,
  options=[("HashSet makes no guarantees about the order of iteration.", "Right."),
           ("TreeSet orders its elements based on their values.", "Right."),
           ("HashSet is the worst-performing implementation.", "Wrong: it is the fastest."),
           ("TreeSet has no order guarantees.", "Wrong: it is ordered by value.")],
  ans=[0, 1], explain="Jan 2023 Q35, Jan 2024 Q45.",
  know=["sd-collections"], src="Collections s8"),

Q(id="S9-03", topic="W9", name="queue methods", tags=["collections"],
  prompt="Which statements about the Queue interface are correct?" + SA,
  options=[("poll() returns null when the queue is empty.", "Right."),
           ("peek() returns the head without removing it.", "Right."),
           ("remove() returns null when the queue is empty.", "Wrong: it throws NoSuchElementException."),
           ("offer() throws IllegalStateException when the queue is full.", "Wrong: offer returns false; add throws.")],
  ans=[0, 1], explain="Pairs: add/offer, remove/poll, element/peek. The first of each throws; the second returns a special value.",
  know=["sd-collections"], src="Collections s14-15"),

Q(id="S9-04", topic="W9", name="map put", tags=["collections"],
  code=MAPPUT,
  prompt="What does this program print?",
  options=[("`1 2`", "Right: each key maps to at most one value, so the second put replaces the first."),
           ("`2 2`", "The key \"a\" is stored once."),
           ("`2 1`", "The second put replaces the value."),
           ("`1 1`", "The value is replaced by 2.")],
  ans=[0], explain="A Map maps keys to values, each key mapping to at most one value.",
  know=["sd-collections"], src="Collections s17",
  check=JOUT(MAPPUT)),

Q(id="S9-05", topic="W9", name="what reflection can do", tags=["reflection"],
  prompt="Which statements about reflection are correct?" + SA,
  options=[("It can be used to change values of fields.", "Right."),
           ("It can be used to dynamically invoke methods.", "Right."),
           ("It can be used to construct new objects.", "Right."),
           ("Reflective operations run faster than ordinary ones.", "Wrong: they are slower, because JVM optimisations can't be applied.")],
  ans=[0, 1, 2], explain="Jan 2023 Q36, Q39 (adapted).",
  know=["sd-reflection"], src="Reflection s2, s13"),

Q(id="S9-06", topic="W9", name="getFields", tags=["reflection"],
  prompt="Which statements about getFields() and getDeclaredFields() are correct?" + SA,
  options=[("getFields() returns Field instances including inherited ones.", "Right: public fields only, inherited included."),
           ("getDeclaredFields() returns Field instances not including inherited ones.", "Right: all access levels, declared in this class only."),
           ("getFields() returns private fields too.", "Wrong: public only."),
           ("getDeclaredFields() includes inherited fields.", "Wrong.")],
  ans=[0, 1], explain="Jan 2023 Q37.",
  know=["sd-reflection"], src="Reflection s6"),

Q(id="S9-07", topic="W9", name="field counts", tags=["reflection"],
  code=FIELDS,
  prompt="What does this program print?",
  options=[("`2 3`", "Right: public incl. inherited = a, c; declared in Sub = c, d, e."),
           ("`3 3`", "getFields() sees only public fields: a and c."),
           ("`2 5`", "getDeclaredFields() does not include inherited fields."),
           ("`5 5`", "Neither method returns every field of both classes.")],
  ans=[0], explain="getFields: public, inherited included. getDeclaredFields: every access level, this class only.",
  know=["sd-reflection"], src="Reflection s6",
  check=JOUT(FIELDS)),

Q(id="S9-08", topic="W9", name="newInstance", tags=["reflection"],
  prompt="Which statements are correct?" + SA,
  options=[("Constructor.newInstance() can invoke any constructor, whatever its number of parameters.", "Right."),
           ("Class.newInstance() can only invoke the no-argument constructor.", "Right."),
           ("Class.newInstance() can invoke private constructors.", "Wrong: it requires the constructor to be visible."),
           ("Constructor.newInstance() can only invoke the no-argument constructor.", "Wrong: that is Class.newInstance().")],
  ans=[0, 1], explain="Jan 2023 Q38, Jan 2024 Q49. That is why Constructor.newInstance() is preferred.",
  know=["sd-reflection"], src="Reflection s9"),

# =============================== Week 10: sockets, RMI I ===============================
Q(id="S10-01", topic="W10", name="TCP", tags=["networking"],
  prompt="Which statements about TCP are correct?" + SA,
  options=[("It establishes a link between the two communicating machines.", "Right: a three-way handshake."),
           ("It guarantees the order of data transmission.", "Right."),
           ("It doesn't retransmit data received with errors.", "Wrong: TCP retransmits."),
           ("It sends independent datagrams without a connection.", "Wrong: that is UDP.")],
  ans=[0, 1], explain="Jan 2023 Q40 (adapted).",
  know=["sd-sockets"], src="Sockets s5"),

Q(id="S10-02", topic="W10", name="TCP and UDP", tags=["networking"],
  prompt="Which statements about TCP and UDP are correct?" + SA,
  options=[("Once a TCP link is set up, TCP guarantees the order of data delivery.", "Right."),
           ("UDP is not connection-based, and no link is set up.", "Right."),
           ("Once the link is set up, UDP guarantees the order of delivery.", "Wrong: UDP sets up no link and guarantees no order."),
           ("UDP guarantees the delivery of data.", "Wrong: neither order nor delivery.")],
  ans=[0, 1], explain="Jan 2024 Q47.",
  know=["sd-sockets"], src="Sockets s5-6"),

Q(id="S10-03", topic="W10", name="socket steps", tags=["networking"],
  prompt="What is the correct order of the steps for reading from and writing to a socket?",
  options=[("Open a socket; open the streams; read/write following the server's protocol; close the streams; close the socket.", "Right."),
           ("Open the streams; open a socket; read/write; close the socket; close the streams.", "The socket must exist before you can open streams on it."),
           ("Open a socket; read/write; open the streams; close the socket.", "You read and write through the streams, so open them first."),
           ("Open a socket; open the streams; read/write; close the socket; close the streams.", "Close the streams before the socket.")],
  ans=[0], explain="Class test Q11 (5 marks, one per step).",
  know=["sd-sockets"], src="Sockets s9; class test Q11"),

Q(id="S10-04", topic="W10", name="ports", tags=["networking"],
  prompt="Which statements about ports are correct?" + SA,
  options=[("A port number is 16 bits.", "Right."),
           ("Ports 0-1023 are well-known ports.", "Right."),
           ("When a server accepts a connection, it stops listening on its original socket.", "Wrong: it gets a NEW socket and keeps listening on the original."),
           ("DatagramSocket uses TCP.", "Wrong: UDP.")],
  ans=[0, 1], explain="The IP address is 32-bit and the port 16-bit.",
  know=["sd-sockets"], src="Sockets s7-8"),

Q(id="S10-05", topic="W10", name="RMI application", tags=["rmi"],
  prompt="Which steps are part of how an RMI application works?" + SA,
  options=[("The server generates accessible references to the remote objects.", "Right."),
           ("The server waits for clients to obtain a reference to a remote object.", "Right."),
           ("The client invokes a method on the object through its reference.", "Right."),
           ("The client makes the remote objects.", "Wrong: the server makes them.")],
  ans=[0, 1, 2], explain="Jan 2023 Q42.",
  know=["sd-rmi"], src="RMI s2"),

Q(id="S10-06", topic="W10", name="RMI components", tags=["rmi"],
  prompt="Which are the basic components of Java RMI?" + SA,
  options=[("Registry", "Right: relates remote objects with names."),
           ("Server", "Right: binds names to remote objects."),
           ("Client", "Right: looks objects up and invokes methods."),
           ("Channel", "Wrong: not one of the three.")],
  ans=[0, 1, 2], explain="Jan 2023 Q43.",
  know=["sd-rmi"], src="RMI s4"),

Q(id="S10-07", topic="W10", name="remote service steps", tags=["rmi"],
  prompt="Creating a remote service: what comes right after generating the client and server helpers (stubs and skeletons)?",
  options=[("Start the RMI registry.", "Right: then start the remote service."),
           ("Make a remote interface.", "That is the first step."),
           ("Make the remote implementation.", "That is the second step."),
           ("Make the client create the remote object.", "The server makes remote objects.")],
  ans=[0], explain="1 remote interface, 2 remote implementation, 3 generate helpers, 4 start the RMI registry, 5 start the remote service.",
  know=["sd-rmi"], src="RMI s6"),

Q(id="S10-08", topic="W10", name="remote interface", tags=["rmi"],
  prompt="Which statements about remote interfaces are correct?" + SA,
  options=[("A remote interface extends java.rmi.Remote.", "Right."),
           ("Each of its methods declares that it throws java.rmi.RemoteException.", "Right."),
           ("Task<T> in the compute engine must also throw RemoteException.", "Wrong: Task does not extend Remote, so its methods need not."),
           ("The client interacts with the implementation class directly.", "Wrong: clients only ever use the remote interface.")],
  ans=[0, 1], explain="Compute extends Remote, and executeTask throws RemoteException.",
  know=["sd-rmi"], src="RMI s5, s10"),

# =============================== Week 11: RMI II ===============================
Q(id="S11-01", topic="W11", name="RMI layers", tags=["rmi"],
  prompt="Which of these are layers of the RMI architecture?" + SA,
  options=[("The stub & skeleton layer", "Right."), ("The remote reference layer", "Right."), ("The transport layer", "Right: TCP/IP."),
           ("The presentation layer", "Wrong: the four are application, stub & skeleton, remote reference and transport.")],
  ans=[0, 1, 2], explain="Jan 2023 Q46 (adapted).",
  know=["sd-rmi2"], src="RMI2 s7"),

Q(id="S11-02", topic="W11", name="passing references", tags=["rmi"],
  prompt="Which statements about RMI are correct?" + SA,
  options=[("A reference to a remote object can be passed as an argument in any method invocation.", "Right."),
           ("A reference to a remote object can be returned as a result in any method invocation.", "Right."),
           ("A reference to a remote object can't be passed as an argument.", "Wrong."),
           ("A reference to a remote object can't be returned as a result.", "Wrong.")],
  ans=[0, 1], explain="Jan 2023 Q47: one of the ways the distributed model is like the local one.",
  know=["sd-rmi2"], src="RMI2 s8"),

Q(id="S11-03", topic="W11", name="copy or reference", tags=["rmi"],
  prompt="Which statements about RMI argument passing are correct?" + SA,
  options=[("A remote object is passed by reference.", "Right."),
           ("Non-remote arguments to a remote method invocation are passed by copy.", "Right."),
           ("A remote object is passed by copying the actual remote implementation.", "Wrong."),
           ("Non-remote arguments are passed by reference.", "Wrong: by copy.")],
  ans=[0, 1], explain="Jan 2023 Q48: one of the ways the distributed model differs from the local one.",
  know=["sd-rmi2"], src="RMI2 s9"),

Q(id="S11-04", topic="W11", name="stubs", tags=["rmi"],
  prompt="Which statements about stubs and skeletons are correct?" + SA,
  options=[("The stub & skeleton layer is one of the four layers of the RMI architecture.", "Right."),
           ("A stub implements the same set of remote interfaces as the remote object.", "Right."),
           ("A stub can be cast to any of the interfaces the remote object implements.", "Right."),
           ("A stub is a copy of the remote object's implementation running on the client.", "Wrong: it forwards calls; the implementation stays on the server.")],
  ans=[0, 1, 2], explain="Jan 2024 Q50 and the RMI II exercise.",
  know=["sd-rmi2"], src="RMI2 s7, s11"),

Q(id="S11-05", topic="W11", name="class loaders", tags=["rmi"],
  prompt="In which order of precedence are the JVM's class loaders used?",
  options=[("Bootstrap, extensions, system", "Right."),
           ("System, extensions, bootstrap", "The bootstrap loader (core libraries) comes first."),
           ("Extensions, bootstrap, system", "The bootstrap loader comes first."),
           ("Bootstrap, system, extensions", "Extensions come before the system class path.")],
  ans=[0], explain="So a class of the same name in an installed extension wins over one on your class path.",
  know=["sd-rmi2"], src="RMI2 s3"),

Q(id="S11-06", topic="W11", name="dynamic code loading", tags=["rmi"],
  prompt="What is dynamic code loading in RMI?",
  options=[("Downloading a class definition along with an object reference, so new types and behaviour enter a JVM at runtime.", "Right."),
           ("Downloading a method from the server to run it on the client instead.", "RMI downloads class definitions; remote methods run on the server."),
           ("Recompiling the server while it runs.", "Nothing is recompiled."),
           ("Loading all classes when the JVM starts.", "Classes are downloaded on demand.")],
  ans=[0], explain="A program's behaviour can be extended at runtime; classes must be downloadable on demand.",
  know=["sd-rmi2"], src="RMI2 s2"),
]
