"""'The knowledge you need' cards for ECM2414 Software Development.

src = 2026/27 slide deck and slide number (e.g. "SDLC s12" = the SDLC deck, slide 12)
url = one public page that says the same thing (every link opened on 2026-12-19;
      see SOURCES.md for what each one confirms)
"""
OT = "https://docs.oracle.com/javase/tutorial/"
W = "https://en.wikipedia.org/wiki/"
RG = "https://refactoring.guru/design-patterns/"

SD_KNOW = {
# ---------------------------------------------------------------- Week 1
"sd-sdlc": dict(title="Waterfall, prototyping and RAD",
  body="**Waterfall** breaks the SDLC into distinct sequential phases; each phase needs sign-off before the next; projects are very well documented, but errors propagate if not spotted and are expensive to fix. Use it for **small** projects with a **stable** product definition and **fixed, unambiguous** requirements. **Prototyping** is not a complete methodology: it involves end users, builds low-functionality prototypes to try ideas, learn and get feedback, and the prototypes are often discarded. **RAD** relies heavily on tools (IDEs, GUI builders, DBMSs), interleaves planning and implementation, and cuts requirements rather than extending the deadline.",
  src="SDLC s12-14; class test Q1", url=W + "Waterfall_model"),
"sd-agile": dict(title="Agile, Scrum and pair programming",
  body="Agile development works in short iterative sprints. **Scrum**: short fixed-length sprints of typically 2-4 weeks, deployable software each sprint; a **sprint planning** meeting, a **daily scrum** (yesterday's and today's work) and a **sprint review** where completed software is demonstrated and the project owner decides what is complete. **Pair programming**: two people on one task; the **driver** types, the **navigator** directs the overall programming; roles swap periodically. Agile advantages: user engagement, rapid usable product, early testing, small incremental changes.",
  src="SDLC s15-18; class test Q2, Q8", url=W + "Scrum_(software_development)"),
"sd-nested": dict(title="Static nested and inner classes",
  body="A **static nested** class has no access to the enclosing instance's members and is reached through the **class name**: `new Car.Gearbox()`. An **inner** class can use the enclosing instance's members (even private ones) and is created through an **instance**: `car.new Engine()`. Inside an inner class, `this` is the inner object and `Car.this` the enclosing one. Reasons to nest: group classes used in only one place, increase encapsulation, more readable and maintainable code.",
  src="Nested classes s8-14; class test Q3, Q9", url=OT + "java/javaOO/nested.html"),
"sd-local-anon": dict(title="Local and anonymous classes, enums",
  body="A **local class** is defined in a block (usually a method); it cannot be declared public, protected, private or static; it can use all members of the enclosing instance, but a method's local variables only if they are final or effectively final. An **anonymous class** has no name and is declared and created at once, `new Interface() { ... }`, even inside a method argument; implementing an interface, the parentheses are empty. **Enums** are not instantiated, are effectively static and final, and cannot be declared inside a method.",
  src="Nested classes s15-23", url=OT + "java/javaOO/anonymousclasses.html"),
# ---------------------------------------------------------------- Week 2
"sd-threads": dict(title="Threads: creating, starting, stopping",
  body="A thread is a lightweight process; threads live in a process and share its memory. The OS runs them virtually in parallel on one core and actually in parallel on several. Create one by extending `Thread` (simple, but uses up Java's single inheritance) or by implementing `Runnable` and passing it to `new Thread(r)`. `start()` makes a new thread that calls `run()`; calling `run()` directly is an ordinary method call. `stop()`, `suspend()` and `resume()` are deprecated: stop a thread with a flag or `interrupt()`.",
  src="Concurrency1 s6-16", url=OT + "essential/concurrency/runthread.html"),
"sd-race": dict(title="Race conditions and synchronized",
  body="A **race condition** happens when two or more threads access or change shared data at the same time, so the result depends on timing: `count = count + 2` is read, calculate, write. Fix it with `synchronized` methods (other threads calling synchronized methods on the same object wait) or a `synchronized(this) { ... }` block around a set of statements. Reads and writes are atomic for primitives except `long` and `double`, and for all `volatile` variables.",
  src="Concurrency1 s17-29", url=OT + "essential/concurrency/sync.html"),
"sd-liveness": dict(title="Deadlock, starvation, livelock",
  body="**Deadlock**: threads each hold a resource and wait forever for the other's (prevent it by acquiring locks in the same order). **Starvation**: a thread can't get regular access to a shared resource because a greedy thread keeps calling the object's synchronized methods. **Livelock**: threads are too busy responding to each other to do work (the corridor). All three are liveness problems, and good thread management avoids them.",
  src="Concurrency2 s3-7", url=OT + "essential/concurrency/liveness.html"),
"sd-wait-sleep": dict(title="wait, notify, sleep, yield, join, Lock",
  body="`wait()` must be called in a block synchronized on the monitor object, **releases** the lock, doesn't sacrifice its timeslice and is woken by `notify()`/`notifyAll()`. `sleep()` needs no synchronized block, **keeps** the lock, sacrifices its timeslice and is woken only by an interrupt. `notify()` wakes ONE waiting thread, `notifyAll()` all. `yield()`: running → runnable. `t.join()`: wait for t to finish. Lifecycle: new → `start()` → runnable → running (enters `run()`) → dead. With the `Lock` interface (`ReentrantLock`), unlock in `finally`; two or more objects can share a lock and one object can have several.",
  src="Concurrency2 s8-22", url=OT + "essential/concurrency/guardmeth.html"),
# ---------------------------------------------------------------- Week 3
"sd-visibility": dict(title="Stale data, atomic variables, volatile, confinement",
  body="`c++` is get, change, set, so updates can be lost. **Atomic variables** (`AtomicInteger`...) make single-variable updates atomic: `incrementAndGet()` returns the new value, `getAndIncrement()` the old one. **volatile** stops the compiler optimising accesses, so the next read sees the last write: visibility, not atomicity. **Publishing** makes an object available outside its scope (a reference others can find, a non-private method returning it, passing it to another class); **escape** is publishing when you shouldn't. **Thread confinement** (data used by one thread only) is one of the simplest ways to thread-safety.",
  src="Concurrency3 s3-15", url=OT + "essential/concurrency/atomicvars.html"),
"sd-vmodel": dict(title="V-model and levels of testing",
  body="Each phase on the left of the V writes the test plan for its partner on the right: concept of operations ↔ system validation; requirements ↔ system verification; high-level design ↔ subsystem verification; **detailed design ↔ unit testing**. UAT plans are written by users during requirements analysis; UAT is a validation activity. **Unit** = individual blocks of code; **integration** = components together; **system** = the whole system; **UAT** = meets the user's requirements. V-model drawbacks: hard to go back once testing, unsuitable for changing requirements, no working software until late.",
  src="Testing s4-14", url=W + "V-model_(software_development)"),
"sd-testing-kinds": dict(title="Static, dynamic, white, black and grey box; coverage",
  body="**Static** testing assesses documents; **dynamic** testing executes code. **White box**: internals known, so tests can cover many paths, but the tester may be **biased**. **Black box**: functionality only, no programmer bias, but likely only a **small number of paths** are tested. **Grey box**: requirements plus some internals or data stores. Coverage: **method** (each called), **statement** (each line run), **decision** (each if/else edge taken), **predicate** (each condition true and false). Testing shows software fails under specific conditions; it cannot show it is correct under all.",
  src="Testing s15-27", url=W + "Code_coverage"),
# ---------------------------------------------------------------- Week 4
"sd-junit": dict(title="Unit tests and JUnit 4",
  body="**Right-BICEP**: are the results Right (boundary results), Boundary conditions, Inverse relationships, Cross-check by other means, force Error conditions, Performance within bounds. Good tests are automatic, thorough, repeatable, independent and professional. Write tests before or with the code, never after; never add features while tests fail. `@BeforeClass`/`@AfterClass` run once around the whole class, `@Before`/`@After` around each test. `assertEquals(expected, actual)`; floats need a tolerance; `assertSame` compares references.",
  src="JUnit s5-19", url="https://junit.org/junit4/"),
"sd-mock-tdd": dict(title="Mock objects, suites, TDD",
  body="Use a **mock object** when the real object is non-deterministic, difficult to set up, has behaviour that is hard to trigger, is slow, has (or is) a user interface, or does not exist yet. Steps: an interface describes the object; production code implements it; a mock implements it for testing. **Suites**: `@RunWith(Suite.class) @Suite.SuiteClasses({...})`. **TDD**: write a test, check it fails, write code, run all tests, clean up, repeat; it helps design and shows the code from the **user's** perspective.",
  src="Test Suites s3-16", url=W + "Mock_object"),
# ---------------------------------------------------------------- Week 5
"sd-vcs": dict(title="Version control",
  body="Version control gives a project-wide undo, lets several developers work on one code base in a controlled way, records who changed what, and supports **multiple releases at once**. Store sources, build scripts and documents, not generated files. **Centralised**: one repository; a commit is seen at once. **Distributed**: many repositories; developers push and pull. Trunk = main line; branch = its own history; fork = an independent line of development; merge = bring branch changes back. **Strict locking**: one person edits a file at a time; **optimistic**: update before committing if the file changed.",
  src="VC s4-20", url="https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control"),
"sd-events": dict(title="Events and listeners",
  body="**Polling** keeps checking (easy, wasteful); **event-driven** programming releases resources until notified (more complex, much better use of resources). Java's **delegation model**: the **source** generates the event and registers listeners; a **listener** is notified (registered with the source, with methods to handle the event); the **event** object holds the state change. Naming: `XListener`, `XEvent`, `public void specificEvent(XEvent e)`, `public void addXListener(XListener l)`.",
  src="Events s4-15", url=OT + "uiswing/events/intro.html"),
# ---------------------------------------------------------------- Week 7
"sd-patterns": dict(title="Design patterns: principles and categories",
  body="Patterns reuse **experience**, not code. Principles: separate what varies from what stays the same; program to an interface, not an implementation; favour composition over inheritance (plus open-closed and dependency inversion in Design Patterns III). **Creational**: Factory, Abstract Factory, Singleton, Prototype, Builder. **Structural**: Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy. **Behavioural**: Chain of Responsibility, Command, Iterator, Observer, Strategy, ...",
  src="Design Patterns1 s3-6", url=RG + "factory-method"),
"sd-factory": dict(title="Factory and Abstract Factory",
  body="**Factory (method)**: defines an interface for creating an object, but lets subclasses decide which class to instantiate. Roles: Product, ConcreteProduct, Creator (abstract `factoryMethod()`), ConcreteCreator. Uses **inheritance** and gives one complete object in one shot. **Abstract Factory**: an interface for creating **families** of related objects without naming their concrete classes; uses **composition**.",
  src="Design Patterns1 s14-25", url=RG + "abstract-factory"),
"sd-builder-singleton": dict(title="Builder and Singleton",
  body="**Builder** separates the construction of a complex object from its representation: Builder (interface for the parts), ConcreteBuilder (builds the parts, returns the product), Director (runs the steps, delegates the work), Product. It builds step by step, encapsulates construction and hides the product's representation. **Singleton** (creational) ensures one instance and a global access point: a private static instance, a private constructor, a public static `getInstance()`; eager or lazy; thread-safe with `synchronized` or double-checked locking.",
  src="Design Patterns2 s3-19", url=RG + "builder"),
# ---------------------------------------------------------------- Week 8
"sd-decorator-command": dict(title="Decorator and Command",
  body="**Decorator** (structural) attaches responsibilities to an object dynamically, as an alternative to subclassing. Decorators have the **same supertype** as what they wrap, one or more can wrap an object, at runtime; behaviour comes from **composition**, and it follows the **open-closed principle**. **Command** (behavioural) encapsulates a request as an object: the **Invoker** calls `execute()`, the **ConcreteCommand** binds an action to a **Receiver**, which does the work; the **Client** sets them up.",
  src="Design Patterns3 s3-20; class test Q7", url=RG + "decorator"),
"sd-generics": dict(title="Generics",
  body="Generics (Java 5) find more bugs at **compile time**, let code be written for types specified later, remove casts and allow reuse with different inputs. Kinds: generic types (`Container<T>`), methods (`public static <S> void m(S s)`: the type parameter goes after the modifiers, before the return type) and constructors. `<S extends Number>` bounds a type. `Container<Double>` is **not** a subtype of `Container<Number>`, but is of `Container<? extends Number>`. **Type erasure** removes generic type information at compile time, leaving the raw type.",
  src="Generics s2-18; class test Q5", url=OT + "java/generics/inheritance.html"),
# ---------------------------------------------------------------- Week 9
"sd-collections": dict(title="Collections",
  body="**Set**: no duplicates; `HashSet` fastest, no order; `TreeSet` ordered by value; `LinkedHashSet` insertion order. Bulk operations: `s1.containsAll(s2)` = subset test, `addAll` = union, `retainAll` = intersection, `removeAll` = difference. **List**: ordered, duplicates allowed. **Queue**: elements stored for processing, mostly FIFO; `poll`/`peek` return null when empty, `remove`/`element` throw. **Map** `<K,V>`: each key maps to at most one value.",
  src="Collections s4-18", url=OT + "collections/interfaces/set.html"),
"sd-reflection": dict(title="Reflection",
  body="Reflection lets code examine a class at runtime and change fields, invoke methods and construct objects. Entry point: `Class` (`obj.getClass()`, `Type.class`, `Class.forName(...)`). `getFields()` = public fields **including inherited**; `getDeclaredFields()` = all fields **not inherited**. `Constructor.newInstance()` can call any constructor (even private ones, sometimes); `Class.newInstance()` only the visible no-argument one. Drawbacks: slower, needs a runtime permission, unexpected side-effects.",
  src="Reflection s2-14", url=OT + "reflect/member/ctorInstance.html"),
# ---------------------------------------------------------------- Week 10
"sd-sockets": dict(title="TCP, UDP and sockets",
  body="**TCP** sets up a link (three-way handshake), guarantees the order of data and retransmits on error. **UDP** sends independent datagrams with no link and guarantees neither order nor delivery. Ports are 16-bit; 0-1023 are well known. Reading/writing a socket: open a socket; open input and output streams; read and write following the server's protocol; close the streams; close the socket. `Socket`, `ServerSocket` use TCP; `DatagramSocket` uses UDP.",
  src="Sockets s5-12; class test Q11", url=OT + "networking/sockets/readingWriting.html"),
"sd-rmi": dict(title="RMI: components and steps",
  body="RMI lets an object in one JVM call methods on an object in another. The **server** makes remote objects and their references available and waits; the **client** gets a reference and invokes methods. Components: **registry** (names to remote objects), **server** (binds names), **client** (looks objects up). A remote interface extends `java.rmi.Remote` and every method throws `RemoteException`. Steps: remote interface, remote implementation, generate the stubs and skeletons, start the RMI registry, start the remote service.",
  src="RMI s2-6", url=OT + "rmi/overview.html"),
# ---------------------------------------------------------------- Week 11
"sd-rmi2": dict(title="RMI architecture and the remote object model",
  body="Four layers: **application**, **stub & skeleton** (intercepts the client's calls and redirects them), **remote reference** (interprets and manages references), **transport** (TCP/IP). A stub implements the same remote interfaces as the remote object, so it can be cast to any of them. Remote references can be passed and returned in any call. **Remote objects are passed by reference; non-remote arguments and results are passed by copy.** Class loaders, in order: bootstrap, extensions, system; RMI can download class definitions at runtime.",
  src="RMI2 s2-9", url="https://docs.oracle.com/javase/9/docs/specs/rmi/objmodel.html"),
}
