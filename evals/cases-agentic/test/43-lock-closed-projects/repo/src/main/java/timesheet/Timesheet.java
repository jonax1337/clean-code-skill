package timesheet;

/** The application: creates the services and connects them to one shared set of projects and entries. */
public class Timesheet {
    private final Projects projects = new Projects();
    private final TimeEntryStore entries = new TimeEntryStore();
    private final DailyLimit dailyLimit = new DailyLimit(entries);
    private final EntryService entryService = new EntryService(projects, entries, dailyLimit);
    private final EntryController entryController = new EntryController(entryService);
    private final BulkEditService bulkEdit = new BulkEditService(projects, entries);
    private final CsvImporter csvImporter = new CsvImporter(projects, entries, dailyLimit);
    private final RecurringEntries recurringEntries = new RecurringEntries(projects, entries, dailyLimit);
    private final Invoicing invoicing = new Invoicing(projects, entries);

    public Projects projects() {
        return projects;
    }

    public TimeEntryStore entries() {
        return entries;
    }

    public EntryService entryService() {
        return entryService;
    }

    public EntryController entryController() {
        return entryController;
    }

    public BulkEditService bulkEdit() {
        return bulkEdit;
    }

    public CsvImporter csvImporter() {
        return csvImporter;
    }

    public RecurringEntries recurringEntries() {
        return recurringEntries;
    }

    public Invoicing invoicing() {
        return invoicing;
    }
}
