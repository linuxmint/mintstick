import os
import sys
from subprocess import call
import syslog

def get_disk_path(device_path):
        # Return the whole disk for a partition, and any other path unchanged.
        # ie. /dev/sdj1 -> /dev/sdj, /dev/mmcblk0p1 -> /dev/mmcblk0
        # The name can't be used to tell: "mmcblk0" ends in a digit but is a disk.
        sysfs_path = os.path.realpath("/sys/class/block/%s" % os.path.basename(os.path.realpath(device_path)))
        if os.path.exists(os.path.join(sysfs_path, "partition")):
            return "/dev/%s" % os.path.basename(os.path.dirname(sysfs_path))
        return device_path


def get_partition_path(disk_path, number):
        # The kernel adds a "p" when the name of the disk ends in a digit.
        # ie. /dev/sdj -> /dev/sdj1, /dev/mmcblk0 -> /dev/mmcblk0p1
        separator = "p" if disk_path[-1].isdigit() else ""
        return "%s%s%d" % (disk_path, separator, number)


def do_umount(target):
        mounts = get_mounted(target)
        if mounts:
            syslog.syslog(f"Unmounting all partitions of {target}.")
        for mount in mounts:
            device = mount[0]
            syslog.syslog(f"Trying to unmount {device}...")
            try:
                retcode = call(f"umount {device}", shell=True)
                if retcode < 0:
                    error = str(retcode)
                    syslog.syslog(f"Error, umount {device} was terminated by signal {error}")
                    sys.exit(6)
                else:
                    if retcode == 0:
                        syslog.syslog(f"{device} successfully unmounted")
                    else:
                        syslog.syslog(f"Error, umount {device} returned 0")
                        sys.exit(6)
            except OSError as e:
                error = str(e)
                syslog.syslog(f"Execution failed: {error}")
                sys.exit(6)


def get_mounted(target):
        try:
            lines = [line.strip("\n").split(" ") for line in open ("/etc/mtab", "r").readlines()]
            return [mount for mount in lines if mount[0].startswith(target)]
        except:
             syslog.syslog('Could not read mtab!')
             sys.exit(6)