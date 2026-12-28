export const HELP = `Usage: crew COMMAND [options]

Commands:
  list                 list the tasks
  next                 show the open task to pick up next
  show ID              show everything about one task
  summary              count open and done tasks for each crew member

Options of every command:
  --file PATH          read the tasks from PATH (default: tasks.json)
  --help               print this help

Options of list:
  --area AREA          only tasks of one area (lighting, sound, set, props)
  --open               only tasks that are not done
  --due-before DATE    only tasks due before DATE (YYYY-MM-DD)
  --sort KEY           sort the tasks (due, priority, title)
  --group-by KEY       group the text output (area, assignee)
  --json               print the tasks as a JSON array
`;
