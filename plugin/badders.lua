vim.api.nvim_create_user_command("Badders", function(args)
  require("badders").play(args.fargs[1])
end, {
  nargs = "?",
  desc = "Play badminton",
  complete = function(typed)
    return vim.tbl_filter(function(name) return vim.startswith(name, typed) end, require("badders").programs)
  end,
})
